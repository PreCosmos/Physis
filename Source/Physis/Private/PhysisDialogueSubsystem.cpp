#include "PhysisDialogueSubsystem.h"

#include <atomic>

#include "AudioCaptureCore.h"
#include "Async/Async.h"
#include "Components/AudioComponent.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformFileManager.h"
#include "HAL/PlatformProcess.h"
#include "HttpModule.h"
#include "Interfaces/IHttpRequest.h"
#include "Interfaces/IHttpResponse.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "Modules/ModuleManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Sound/SoundGroups.h"
#include "Sound/SoundWaveProcedural.h"
#include "Tasks/Pipe.h"

#if PLATFORM_LINUX
#include <sys/stat.h>
#endif

THIRD_PARTY_INCLUDES_START
#include "sherpa-onnx/c-api.h"
THIRD_PARTY_INCLUDES_END

DEFINE_LOG_CATEGORY_STATIC(LogPhysisDialogue, Log, All);

static TAutoConsoleVariable<int32> CVarPhysisDialogueDump(
	TEXT("physis.Dialogue.Dump"),
	0,
	TEXT("1: write each spoken answer to Saved/Dialogue/answer.wav and each recorded question to question.wav."),
	ECVF_Default);

namespace PhysisDialogue
{
	enum EState { Off = 0, Loading = 1, Ready = 2, Listening = 3, Thinking = 4, Speaking = 5 };

	// Kokoro's sample rate, and so the rate of everything spoken.
	constexpr int32 Rate = 24000;
	// A recording shorter than this is a slip of the finger; one longer than MaxListen is cut there.
	constexpr double MinListen = 0.35;
	constexpr double MaxListen = 30.0;
	// A sentence is sent to Kokoro once it is at least this long (shorter ones join the next).
	constexpr int32 MinSentence = 24;
	// Silence after each sentence, seconds.
	constexpr float SentenceGap = 0.14f;
	// The language server must answer its health check within this long of being started.
	constexpr double ServerStartLimit = 180.0;

	// ---------------------------------------------------------------- sherpa-onnx, loaded at run time

#define PHYSIS_SHERPA_FUNCTIONS(X) \
	X(SherpaOnnxCreateOfflineRecognizer) X(SherpaOnnxCreateOfflineStream) X(SherpaOnnxDestroyOfflineStream) \
	X(SherpaOnnxAcceptWaveformOffline) X(SherpaOnnxDecodeOfflineStream) X(SherpaOnnxGetOfflineStreamResult) \
	X(SherpaOnnxDestroyOfflineRecognizerResult) X(SherpaOnnxCreateOfflineTts) X(SherpaOnnxOfflineTtsSampleRate) \
	X(SherpaOnnxOfflineTtsGenerateWithConfig) X(SherpaOnnxDestroyOfflineTtsGeneratedAudio)

	struct FSherpa
	{
#define X(Name) decltype(&::Name) Name = nullptr;
		PHYSIS_SHERPA_FUNCTIONS(X)
#undef X
		void* Runtime = nullptr;
		void* Library = nullptr;

		bool Load(const FString& Dir)
		{
#if PLATFORM_WINDOWS
			const TCHAR* RuntimeName = TEXT("onnxruntime.dll");
			const TCHAR* LibraryName = TEXT("sherpa-onnx-c-api.dll");
#else
			const TCHAR* RuntimeName = TEXT("libonnxruntime.so");
			const TCHAR* LibraryName = TEXT("libsherpa-onnx-c-api.so");
#endif
			FPlatformProcess::PushDllDirectory(*Dir);
			Runtime = FPlatformProcess::GetDllHandle(*(Dir / RuntimeName));
			Library = FPlatformProcess::GetDllHandle(*(Dir / LibraryName));
			FPlatformProcess::PopDllDirectory(*Dir);
			if (!Library)
			{
				return false;
			}
			bool bAll = true;
#define X(Name) Name = (decltype(Name))FPlatformProcess::GetDllExport(Library, TEXT(#Name)); bAll = bAll && Name != nullptr;
			PHYSIS_SHERPA_FUNCTIONS(X)
#undef X
			return bAll;
		}
	};

	// ---------------------------------------------------------------- voices

	// Kokoro v1.0's English voices in the order of its voice table (speaker id = index).
	static const TCHAR* const VoiceNames[] = {
		TEXT("af_alloy"), TEXT("af_aoede"), TEXT("af_bella"), TEXT("af_heart"), TEXT("af_jessica"), TEXT("af_kore"), TEXT("af_nicole"),
		TEXT("af_nova"), TEXT("af_river"), TEXT("af_sarah"), TEXT("af_sky"), TEXT("am_adam"), TEXT("am_echo"), TEXT("am_eric"),
		TEXT("am_fenrir"), TEXT("am_liam"), TEXT("am_michael"), TEXT("am_onyx"), TEXT("am_puck"), TEXT("am_santa"), TEXT("bf_alice"),
		TEXT("bf_emma"), TEXT("bf_isabella"), TEXT("bf_lily"), TEXT("bm_daniel"), TEXT("bm_fable"), TEXT("bm_george"), TEXT("bm_lewis") };

	static int32 VoiceId(const FString& Voice)
	{
		for (int32 Index = 0; Index < UE_ARRAY_COUNT(VoiceNames); ++Index)
		{
			if (Voice == VoiceNames[Index])
			{
				return Index;
			}
		}
		return 21;
	}

	/**
	 * What kind of speaker a person is: the play-time counterpart of KINDS in Tools/build_physis_voice.py, which sets
	 * the authored lines in their spaces with ffmpeg. The same ideas with plain filters: Kokoro's speed, a pitch
	 * drop (resampling; Speed already makes up the time), a ring modulator, feedback combs for a metal body, a
	 * doubled voice, the band, a little overdrive, and a small reverb.
	 */
	struct FVoiceKind
	{
		const TCHAR* Name;
		float Speed, Pitch, RingHz, RingDepth;
		float CombMs[2], CombFeedback[2];
		float EchoMs, EchoGain, HighPass, LowPass, Drive, Rt60, Wet;
	};

	static const FVoiceKind Kinds[] = {
		{ TEXT("human"),     0.90f, 1.00f,  0.f, 0.00f, { 0.0f, 0.0f }, { 0.00f, 0.00f },  0.f, 0.00f,  70.f,    0.f, 0.f, 0.34f, 0.07f },
		{ TEXT("robot"),     0.90f, 1.00f, 72.f, 0.24f, { 1.6f, 0.0f }, { -0.30f, 0.00f }, 0.f, 0.00f, 230.f, 5200.f, 0.f, 0.45f, 0.10f },
		{ TEXT("mechanoid"), 0.98f, 0.92f,  0.f, 0.00f, { 2.3f, 3.9f }, { 0.45f, 0.30f },  0.f, 0.00f,  80.f,    0.f, 0.f, 1.10f, 0.16f },
		{ TEXT("mecha"),     0.98f, 0.80f,  0.f, 0.00f, { 7.5f, 0.0f }, { 0.50f, 0.00f },  0.f, 0.00f,  40.f, 6000.f, 0.f, 1.70f, 0.20f },
		{ TEXT("light"),     0.90f, 1.00f,  0.f, 0.00f, { 0.0f, 0.0f }, { 0.00f, 0.00f }, 38.f, 0.30f, 110.f,    0.f, 0.f, 2.60f, 0.26f },
		{ TEXT("radio"),     0.90f, 1.00f,  0.f, 0.00f, { 0.0f, 0.0f }, { 0.00f, 0.00f },  0.f, 0.00f, 380.f, 3200.f, 3.f, 0.22f, 0.04f },
		{ TEXT("firstone"),  0.93f, 0.90f,  0.f, 0.00f, { 0.0f, 0.0f }, { 0.00f, 0.00f }, 46.f, 0.22f,  60.f,    0.f, 0.f, 1.90f, 0.20f },
		{ TEXT("stone"),     0.93f, 0.90f,  0.f, 0.00f, { 4.6f, 0.0f }, { 0.40f, 0.00f },  0.f, 0.00f, 160.f, 4200.f, 0.f, 0.60f, 0.12f },
	};

	static const FVoiceKind& KindOf(const FString& Name)
	{
		for (const FVoiceKind& Kind : Kinds)
		{
			if (Name == Kind.Name)
			{
				return Kind;
			}
		}
		return Kinds[0];
	}

	struct FBiquad
	{
		float B0 = 1.f, B1 = 0.f, B2 = 0.f, A1 = 0.f, A2 = 0.f, Z1 = 0.f, Z2 = 0.f;

		void Set(bool bHigh, float Hz)
		{
			const float W = 2.f * UE_PI * Hz / Rate;
			const float Cos = FMath::Cos(W);
			const float Alpha = FMath::Sin(W) / (2.f * 0.7071f);
			const float A0 = 1.f + Alpha;
			B1 = (bHigh ? -(1.f + Cos) : (1.f - Cos)) / A0;
			B0 = B2 = (bHigh ? (1.f + Cos) : (1.f - Cos)) * 0.5f / A0;
			A1 = -2.f * Cos / A0;
			A2 = (1.f - Alpha) / A0;
		}

		float Run(float In)
		{
			const float Out = B0 * In + Z1;
			Z1 = B1 * In - A1 * Out + Z2;
			Z2 = B2 * In - A2 * Out;
			return Out;
		}
	};

	struct FDelay
	{
		TArray<float> Line;
		int32 At = 0;

		void Set(float Ms)
		{
			Line.Init(0.f, FMath::Max(1, FMath::RoundToInt32(Ms * 0.001f * Rate)));
			At = 0;
		}
		float Read() const { return Line[At]; }
		void Write(float Value)
		{
			Line[At] = Value;
			At = (At + 1) % Line.Num();
		}
	};

	/** One answer's voice treatment; its state runs on from sentence to sentence. Used on the speech pipe only. */
	struct FVoiceFx
	{
		FVoiceKind Kind;
		FBiquad High, Low;
		FDelay Combs[2], Echo, Reverb[4], Pass[2];
		float ReverbFeedback[4] = { 0.f, 0.f, 0.f, 0.f };
		double RingPhase = 0.0;

		explicit FVoiceFx(const FVoiceKind& InKind) : Kind(InKind)
		{
			High.Set(true, FMath::Max(20.f, Kind.HighPass));
			if (Kind.LowPass > 0.f)
			{
				Low.Set(false, Kind.LowPass);
			}
			for (int32 Index = 0; Index < 2; ++Index)
			{
				Combs[Index].Set(FMath::Max(0.1f, Kind.CombMs[Index]));
			}
			Echo.Set(FMath::Max(1.f, Kind.EchoMs));
			static const float ReverbMs[4] = { 29.7f, 37.1f, 41.1f, 43.7f };
			for (int32 Index = 0; Index < 4; ++Index)
			{
				Reverb[Index].Set(ReverbMs[Index]);
				ReverbFeedback[Index] = FMath::Pow(10.f, -3.f * ReverbMs[Index] * 0.001f / FMath::Max(0.05f, Kind.Rt60));
			}
			Pass[0].Set(5.0f);
			Pass[1].Set(1.7f);
		}

		/** Kokoro's take of one sentence, in place. */
		void Sentence(TArray<float>& Samples)
		{
			if (Kind.Pitch != 1.f && Samples.Num() > 1)
			{
				TArray<float> Lower;
				const int32 Count = FMath::FloorToInt32((Samples.Num() - 1) / Kind.Pitch);
				Lower.SetNumUninitialized(Count);
				for (int32 Index = 0; Index < Count; ++Index)
				{
					const float Where = Index * Kind.Pitch;
					const int32 Base = FMath::FloorToInt32(Where);
					Lower[Index] = FMath::Lerp(Samples[Base], Samples[Base + 1], Where - Base);
				}
				Samples = MoveTemp(Lower);
			}
			// Every sentence to the same loudness before the chain, as the authored lines are levelled.
			double Sum = 0.0;
			for (const float Sample : Samples)
			{
				Sum += Sample * Sample;
			}
			const float Rms = Samples.Num() > 0 ? FMath::Sqrt(static_cast<float>(Sum / Samples.Num())) : 0.f;
			const float Gain = Rms > 1e-4f ? FMath::Min(12.f, 0.2f / Rms) : 1.f;
			for (float& Sample : Samples)
			{
				Sample *= Gain;
			}
			const int32 Voiced = Samples.Num();
			Samples.AddZeroed(FMath::RoundToInt32(SentenceGap * Rate));
			Run(Samples);
			// And to the same loudness after it: a narrow band or a ring modulator takes level away, a doubled voice
			// and a long room add it. The gain moves gently from one sentence to the next.
			Sum = 0.0;
			for (int32 Index = 0; Index < Voiced; ++Index)
			{
				Sum += Samples[Index] * Samples[Index];
			}
			const float After = Voiced > 0 ? FMath::Sqrt(static_cast<float>(Sum / Voiced)) : 0.f;
			const float Wanted = After > 1e-4f ? FMath::Clamp(Loudness / After, 0.25f, 4.f) : 1.f;
			OutGain = OutGain > 0.f ? FMath::Lerp(OutGain, Wanted, 0.5f) : Wanted;
			Limit(Samples);
		}

		/** The ring of the room after the last sentence. */
		void Tail(TArray<float>& Samples)
		{
			Samples.Init(0.f, FMath::RoundToInt32((Kind.Rt60 * 0.7f + Kind.EchoMs * 0.001f) * Rate));
			Run(Samples);
			Limit(Samples);
		}

	private:
		// The level every kind of voice ends at (root mean square), near the authored lines' -12 LUFS.
		static constexpr float Loudness = 0.24f;
		float OutGain = 0.f;

		/** The output gain, with peaks above 0.7 rounded off instead of clipped. */
		void Limit(TArray<float>& Samples) const
		{
			const float Gain = OutGain > 0.f ? OutGain : 1.f;
			for (float& Sample : Samples)
			{
				const float Value = Sample * Gain;
				const float Size = FMath::Abs(Value);
				Sample = Size > 0.7f ? FMath::Sign(Value) * (0.7f + 0.29f * FMath::Tanh((Size - 0.7f) / 0.29f)) : Value;
			}
		}

		void Run(TArray<float>& Samples)
		{
			const double RingStep = 2.0 * UE_DOUBLE_PI * Kind.RingHz / Rate;
			for (float& Sample : Samples)
			{
				float Value = High.Run(Sample);
				if (Kind.LowPass > 0.f)
				{
					Value = Low.Run(Value);
				}
				if (Kind.RingDepth > 0.f)
				{
					Value *= (1.f - Kind.RingDepth) + Kind.RingDepth * static_cast<float>(FMath::Sin(RingPhase));
					RingPhase += RingStep;
					if (RingPhase > 2.0 * UE_DOUBLE_PI)
					{
						RingPhase -= 2.0 * UE_DOUBLE_PI;
					}
				}
				for (int32 Index = 0; Index < 2; ++Index)
				{
					if (Kind.CombFeedback[Index] != 0.f)
					{
						Value += Kind.CombFeedback[Index] * Combs[Index].Read();
						Combs[Index].Write(Value);
					}
				}
				if (Kind.Drive > 0.f)
				{
					Value = FMath::Tanh(Value * Kind.Drive) / FMath::Tanh(Kind.Drive) * 0.6f;
				}
				if (Kind.EchoGain > 0.f)
				{
					const float Dry = Value;
					Value += Kind.EchoGain * Echo.Read();
					Echo.Write(Dry);
				}
				// A small Schroeder reverb: four combs, then two all-pass stages.
				float Room = 0.f;
				for (int32 Index = 0; Index < 4; ++Index)
				{
					const float Out = Reverb[Index].Read();
					Reverb[Index].Write(Value + Out * ReverbFeedback[Index]);
					Room += Out;
				}
				Room *= 0.25f;
				for (int32 Index = 0; Index < 2; ++Index)
				{
					const float Held = Pass[Index].Read();
					const float In = Room + Held * 0.6f;
					Pass[Index].Write(In);
					Room = Held - In * 0.6f;
				}
				Value += Kind.Wet * Room * 2.f;
				Sample = Value;
			}
		}
	};

	// ---------------------------------------------------------------- text to Kokoro's phonemes

	static FString SpellNumber(int64 Number)
	{
		static const TCHAR* const Small[] = { TEXT("zero"), TEXT("one"), TEXT("two"), TEXT("three"), TEXT("four"), TEXT("five"), TEXT("six"),
			TEXT("seven"), TEXT("eight"), TEXT("nine"), TEXT("ten"), TEXT("eleven"), TEXT("twelve"), TEXT("thirteen"), TEXT("fourteen"),
			TEXT("fifteen"), TEXT("sixteen"), TEXT("seventeen"), TEXT("eighteen"), TEXT("nineteen") };
		static const TCHAR* const Tens[] = { TEXT(""), TEXT(""), TEXT("twenty"), TEXT("thirty"), TEXT("forty"), TEXT("fifty"), TEXT("sixty"),
			TEXT("seventy"), TEXT("eighty"), TEXT("ninety") };
		if (Number < 20)
		{
			return Small[FMath::Max<int64>(0, Number)];
		}
		if (Number < 100)
		{
			return Number % 10 ? FString::Printf(TEXT("%s %s"), Tens[Number / 10], Small[Number % 10]) : FString(Tens[Number / 10]);
		}
		if (Number < 1000)
		{
			return Number % 100 ? SpellNumber(Number / 100) + TEXT(" hundred and ") + SpellNumber(Number % 100) : SpellNumber(Number / 100) + TEXT(" hundred");
		}
		if (Number < 1000000)
		{
			const FString Rest = Number % 1000 ? (Number % 1000 < 100 ? TEXT(" and ") : TEXT(" ")) + SpellNumber(Number % 1000) : FString();
			return SpellNumber(Number / 1000) + TEXT(" thousand") + Rest;
		}
		return SpellNumber(Number / 1000000) + TEXT(" million") + (Number % 1000000 ? TEXT(" ") + SpellNumber(Number % 1000000) : FString());
	}

	/** Digits as they are said. A bare four-digit number from 1100 to 2999 is a year: 2301 is "twenty three oh one". */
	static FString SpellDigits(const FString& Digits, bool bGrouped)
	{
		const int64 Number = FCString::Atoi64(*Digits);
		if (!bGrouped && Digits.Len() == 4 && Number >= 1100 && Number <= 2999 && (Number / 100) % 10 != 0 && Number % 100 != 0)
		{
			const int64 Low = Number % 100;
			return SpellNumber(Number / 100) + (Low < 10 ? TEXT(" oh ") : TEXT(" ")) + SpellNumber(Low);
		}
		return SpellNumber(Number);
	}

	struct FLexicon
	{
		TMap<FString, FString> Words;
		bool bLoaded = false;

		/** Lines of "word p h o n e m e s" (Kokoro's lexicons) or "word<TAB>phonemes" (the game's own names). The first entry of a word wins. */
		void Load(const FString& File)
		{
			FString Text;
			if (!FFileHelper::LoadFileToString(Text, *File))
			{
				UE_LOG(LogPhysisDialogue, Warning, TEXT("No lexicon at %s"), *File);
				return;
			}
			const TCHAR* At = *Text;
			while (*At)
			{
				const TCHAR* Start = At;
				while (*At && *At != TEXT(' ') && *At != TEXT('\t') && *At != TEXT('\n'))
				{
					++At;
				}
				FString Word(UE_PTRDIFF_TO_INT32(At - Start), Start);
				FString Phonemes;
				while (*At && *At != TEXT('\n'))
				{
					if (*At != TEXT(' ') && *At != TEXT('\t') && *At != TEXT('\r'))
					{
						Phonemes.AppendChar(*At);
					}
					++At;
				}
				if (*At)
				{
					++At;
				}
				if (!Word.IsEmpty() && !Phonemes.IsEmpty() && !Words.Contains(Word))
				{
					Words.Add(MoveTemp(Word), MoveTemp(Phonemes));
				}
			}
			bLoaded = true;
		}
	};

	/** The two English accents of Kokoro's voices: 0 British (b*_ voices), 1 American (a*_ voices). */
	struct FPhonemizer
	{
		FLexicon Names[2];
		FLexicon Base[2];
		FString Dir;

		void Need(int32 Accent)
		{
			if (!Base[Accent].bLoaded)
			{
				Names[Accent].Load(Dir / (Accent ? TEXT("names-us.txt") : TEXT("names-gb.txt")));
				Base[Accent].Load(Dir / TEXT("models/kokoro") / (Accent ? TEXT("lexicon-us-en.txt") : TEXT("lexicon-gb-en.txt")));
			}
		}

		const FString* Known(const FString& Word, int32 Accent) const
		{
			if (const FString* Found = Names[Accent].Words.Find(Word))
			{
				return Found;
			}
			return Base[Accent].Words.Find(Word);
		}

		FString Word(const FString& InWord, int32 Accent) const
		{
			const FString Lower = InWord.ToLower();
			if (const FString* Found = Known(Lower, Accent))
			{
				return *Found;
			}
			// A form the lexicon lacks: the word without its ending, then the ending's sound.
			static const struct { const TCHAR* Ending; const TCHAR* Sound; } Endings[] = {
				{ TEXT("'s"), TEXT("z") }, { TEXT("s'"), TEXT("") }, { TEXT("'"), TEXT("") }, { TEXT("es"), TEXT("\u026Az") }, { TEXT("s"), TEXT("z") },
				{ TEXT("ed"), TEXT("d") }, { TEXT("ing"), TEXT("\u026A\u014B") }, { TEXT("ly"), TEXT("li") }, { TEXT("'ll"), TEXT("l") }, { TEXT("'d"), TEXT("d") },
				{ TEXT("'ve"), TEXT("v") }, { TEXT("'re"), TEXT("\u0279") } };
			for (const auto& Ending : Endings)
			{
				if (Lower.Len() > FCString::Strlen(Ending.Ending) + 1 && Lower.EndsWith(Ending.Ending, ESearchCase::CaseSensitive))
				{
					if (const FString* Found = Known(Lower.LeftChop(FCString::Strlen(Ending.Ending)), Accent))
					{
						return *Found + Ending.Sound;
					}
				}
			}
			const FString Bare = Lower.Replace(TEXT("'"), TEXT(""));
			if (const FString* Found = Known(Bare, Accent))
			{
				return *Found;
			}
			// An unknown word is read letter by letter with each letter's commonest sound: rough, but never silent.
			static const TCHAR* const Letters[26] = { TEXT("\u00E6"), TEXT("b"), TEXT("k"), TEXT("d"), TEXT("\u025B"), TEXT("f"), TEXT("\u0261"), TEXT("h"),
				TEXT("\u026A"), TEXT("\u02A4"), TEXT("k"), TEXT("l"), TEXT("m"), TEXT("n"), TEXT("\u0252"), TEXT("p"), TEXT("k"), TEXT("\u0279"), TEXT("s"), TEXT("t"),
				TEXT("\u028C"), TEXT("v"), TEXT("w"), TEXT("ks"), TEXT("i"), TEXT("z") };
			FString Rough;
			for (const TCHAR Letter : Bare)
			{
				if (Letter >= TEXT('a') && Letter <= TEXT('z'))
				{
					Rough += Letters[Letter - TEXT('a')];
				}
			}
			return Rough;
		}

		FString Text(const FString& In, int32 Accent) const
		{
			FString Out;
			auto Space = [&Out]()
			{
				if (!Out.IsEmpty() && !Out.EndsWith(TEXT(" ")))
				{
					Out.AppendChar(TEXT(' '));
				}
			};
			const int32 Length = In.Len();
			for (int32 At = 0; At < Length;)
			{
				const TCHAR Char = In[At];
				if (FChar::IsAlpha(Char))
				{
					int32 End = At;
					while (End < Length && (FChar::IsAlpha(In[End]) || ((In[End] == TEXT('\'') || In[End] == TEXT('\u2019')) && End + 1 < Length && FChar::IsAlpha(In[End + 1]))))
					{
						++End;
					}
					Space();
					Out += Word(In.Mid(At, End - At).Replace(TEXT("\u2019"), TEXT("'")), Accent);
					Out.AppendChar(TEXT(' '));
					At = End;
				}
				else if (FChar::IsDigit(Char))
				{
					FString Digits;
					bool bGrouped = false;
					int32 End = At;
					while (End < Length && (FChar::IsDigit(In[End]) || (In[End] == TEXT(',') && End + 1 < Length && FChar::IsDigit(In[End + 1]))))
					{
						if (In[End] == TEXT(','))
						{
							bGrouped = true;
						}
						else
						{
							Digits.AppendChar(In[End]);
						}
						++End;
					}
					Space();
					Out += Text(SpellDigits(Digits.Left(15), bGrouped), Accent);
					Out.AppendChar(TEXT(' '));
					At = End;
				}
				else
				{
					static const FString Marks(TEXT(".,;:!?\u2026\u2014"));
					int32 Unused;
					if (Marks.FindChar(Char, Unused))
					{
						Out.TrimEndInline();
						Out.AppendChar(Char);
						Out.AppendChar(TEXT(' '));
					}
					else
					{
						Space();
					}
					++At;
				}
			}
			Out.TrimEndInline();
			return Out;
		}
	};

	// ---------------------------------------------------------------- what stays for the life of the process

	struct FPerson
	{
		FString Speaker, Voice, Kind, Prompt;
	};

	/** The engines are loaded once and shared by every game instance (each Play-In-Editor session has its own). */
	struct FEngines
	{
		FSherpa Sherpa;
		const SherpaOnnxOfflineRecognizer* Recognizer = nullptr;
		const SherpaOnnxOfflineTts* Tts = nullptr;
		FPhonemizer Phonemizer;
		// 0 not started, 1 loading, 2 ready, 3 failed. Speech work runs one task at a time on Pipe.
		std::atomic<int32> Speech{ 0 };
		UE::Tasks::FPipe Pipe{ TEXT("PhysisDialogueSpeech") };

		// 0 not started, 1 asking whether one already runs, 2 started and waited for, 3 answering, 4 warmed up, 5 failed.
		int32 Server = 0;
		FProcHandle ServerProcess;
		double ServerStarted = 0.0;
		double NextHealth = 0.0;
		bool bHealthPending = false;
		bool bWarmPending = false;

		TMap<FString, FPerson> People;
		bool bPeopleLoaded = false;
		FString Dir;
	};

	static FEngines& Engines()
	{
		static FEngines* Instance = new FEngines();
		return *Instance;
	}

	static FString BinDir()
	{
#if PLATFORM_WINDOWS
		return Engines().Dir / TEXT("bin/Win64");
#else
		return Engines().Dir / TEXT("bin/Linux");
#endif
	}

	static void StopServer()
	{
		FEngines& E = Engines();
		if (E.ServerProcess.IsValid())
		{
			FPlatformProcess::TerminateProc(E.ServerProcess, true);
			FPlatformProcess::CloseProc(E.ServerProcess);
			E.ServerProcess.Reset();
		}
	}

	static void LoadPeople()
	{
		FEngines& E = Engines();
		if (E.bPeopleLoaded)
		{
			return;
		}
		E.bPeopleLoaded = true;
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *(E.Dir / TEXT("people.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
		{
			UE_LOG(LogPhysisDialogue, Warning, TEXT("No people at %s"), *(E.Dir / TEXT("people.json")));
			return;
		}
		const TSharedPtr<FJsonObject>* People = nullptr;
		if (Root->TryGetObjectField(TEXT("people"), People))
		{
			for (const auto& Row : (*People)->Values)
			{
				const TSharedPtr<FJsonObject> Object = Row.Value->AsObject();
				if (Object.IsValid())
				{
					FPerson Person;
					Person.Speaker = Object->GetStringField(TEXT("speaker"));
					Person.Voice = Object->GetStringField(TEXT("voice"));
					Person.Kind = Object->GetStringField(TEXT("kind"));
					Person.Prompt = Object->GetStringField(TEXT("prompt"));
					E.People.Add(FString(Row.Key), MoveTemp(Person));
				}
			}
		}
	}

	static void WriteWav(const FString& File, const TArray<int16>& Samples, int32 SampleRate)
	{
		TArray<uint8> Bytes;
		const int32 DataSize = Samples.Num() * 2;
		auto Put32 = [&Bytes](uint32 Value) { Bytes.Append(reinterpret_cast<const uint8*>(&Value), 4); };
		auto Put16 = [&Bytes](uint16 Value) { Bytes.Append(reinterpret_cast<const uint8*>(&Value), 2); };
		Bytes.Append(reinterpret_cast<const uint8*>("RIFF"), 4);
		Put32(36 + DataSize);
		Bytes.Append(reinterpret_cast<const uint8*>("WAVEfmt "), 8);
		Put32(16);
		Put16(1);
		Put16(1);
		Put32(SampleRate);
		Put32(SampleRate * 2);
		Put16(2);
		Put16(16);
		Bytes.Append(reinterpret_cast<const uint8*>("data"), 4);
		Put32(DataSize);
		Bytes.Append(reinterpret_cast<const uint8*>(Samples.GetData()), DataSize);
		FFileHelper::SaveArrayToFile(Bytes, *File);
	}

	/** An answer as it is shown and spoken: no markup, no speaker label, one line. */
	static FString Tidy(FString Text)
	{
		Text.ReplaceInline(TEXT("\r"), TEXT(" "));
		Text.ReplaceInline(TEXT("\n"), TEXT(" "));
		Text.ReplaceInline(TEXT("*"), TEXT(""));
		Text.ReplaceInline(TEXT("_"), TEXT(""));
		Text.ReplaceInline(TEXT("#"), TEXT(""));
		Text.ReplaceInline(TEXT("\u201C"), TEXT(""));
		Text.ReplaceInline(TEXT("\u201D"), TEXT(""));
		Text.ReplaceInline(TEXT("\""), TEXT(""));
		while (Text.ReplaceInline(TEXT("  "), TEXT(" ")) > 0)
		{
		}
		FString Kept;
		Kept.Reserve(Text.Len());
		for (const TCHAR Char : Text)
		{
			// Emoji and other symbols outside the basic plane arrive as surrogate pairs.
			if (!(Char >= 0xD800 && Char <= 0xDFFF) && !(Char >= 0x2600 && Char <= 0x27BF))
			{
				Kept.AppendChar(Char);
			}
		}
		return Kept;
	}
}

using namespace PhysisDialogue;

// ---------------------------------------------------------------- one game instance's conversation

struct FPhysisDialogueImpl
{
	UPhysisDialogueSubsystem* Owner = nullptr;
	FTSTicker::FDelegateHandle TickHandle;

	// The conversation.
	bool bOpen = false;
	FString PersonId;
	FPerson Person;
	float Volume = 1.f;
	int32 Talk = Ready;
	FString Heard, Reply;
	bool bPrimeDue = false;
	// What was said, per person, oldest first: (Physis, the person).
	TMap<FString, TArray<TPair<FString, FString>>> Memory;

	// Each new turn (and each interruption) takes the next number; late results of older turns are dropped.
	int32 Turn = 0;

	// The microphone.
	TUniquePtr<Audio::FAudioCapture> Capture;
	bool bHeld = false;
	bool bMicFailed = false;
	std::atomic<bool> bListening{ false };
	std::atomic<float> Level{ 0.f };
	FCriticalSection MicLock;
	TArray<float> Mic;
	int32 MicRate = 48000;
	double ListenStart = 0.0;

	// The answer in flight.
	TSharedPtr<IHttpRequest, ESPMode::ThreadSafe> Request;
	FCriticalSection StreamLock;
	TArray<uint8> StreamBytes;
	TArray<uint8> LineBytes;
	FString Asked;
	FString Unspoken;
	bool bStreamDone = true;
	// The question is with the recogniser.
	bool bHearing = false;
	int32 Synth = 0;
	double PlayEnd = 0.0;
	TSharedPtr<FVoiceFx, ESPMode::ThreadSafe> Fx;
	TArray<int16> Dump;

	FString Url(const TCHAR* Path) const
	{
		return FString::Printf(TEXT("http://127.0.0.1:%d%s"), Owner->Port, Path);
	}

	bool FilesPresent() const
	{
		const FEngines& E = Engines();
		IFileManager& Files = IFileManager::Get();
#if PLATFORM_WINDOWS
		const TCHAR* Server = TEXT("llama/llama-server.exe");
#else
		const TCHAR* Server = TEXT("llama/llama-server");
#endif
		return Files.FileExists(*(E.Dir / TEXT("people.json"))) && Files.FileExists(*(E.Dir / TEXT("models/llm") / Owner->Model))
			&& Files.FileExists(*(E.Dir / TEXT("models/kokoro/model.onnx"))) && Files.FileExists(*(E.Dir / TEXT("models/stt/encoder.int8.onnx")))
			&& Files.FileExists(*(BinDir() / Server));
	}

	int32 State() const
	{
		const FEngines& E = Engines();
		if (!Owner->bEnabled || E.Speech == 3 || E.Server == 5)
		{
			return Off;
		}
		if (E.Speech == 0 && E.Server == 0)
		{
			return FilesPresent() ? Loading : Off;
		}
		if (E.Speech != 2 || E.Server != 4)
		{
			return Loading;
		}
		return bOpen ? Talk : Ready;
	}

	// ------------------------------------------------------------ engines

	void Warm()
	{
		FEngines& E = Engines();
		if (!Owner->bEnabled || !FilesPresent())
		{
			return;
		}
		LoadPeople();
		if (E.Speech == 0)
		{
			E.Speech = 1;
			const FString Dir = E.Dir;
			const FString Bin = BinDir() / TEXT("sherpa");
			const int32 Threads = FMath::Clamp(Owner->Threads, 1, 16);
			E.Pipe.Launch(UE_SOURCE_LOCATION, [Dir, Bin, Threads]()
			{
				FEngines& E = Engines();
				const double Began = FPlatformTime::Seconds();
				if (!E.Sherpa.Load(Bin))
				{
					UE_LOG(LogPhysisDialogue, Warning, TEXT("sherpa-onnx did not load from %s"), *Bin);
					E.Speech = 3;
					return;
				}
				const FTCHARToUTF8 Encoder(*(Dir / TEXT("models/stt/encoder.int8.onnx"))), Decoder(*(Dir / TEXT("models/stt/decoder.int8.onnx"))),
					Joiner(*(Dir / TEXT("models/stt/joiner.int8.onnx"))), Tokens(*(Dir / TEXT("models/stt/tokens.txt"))),
					Voice(*(Dir / TEXT("models/kokoro/model.onnx"))), Voices(*(Dir / TEXT("models/kokoro/voices.bin"))),
					VoiceTokens(*(Dir / TEXT("models/kokoro/tokens.txt")));
				SherpaOnnxOfflineRecognizerConfig Hear;
				FMemory::Memzero(Hear);
				Hear.feat_config.sample_rate = 16000;
				Hear.feat_config.feature_dim = 80;
				Hear.model_config.transducer.encoder = Encoder.Get();
				Hear.model_config.transducer.decoder = Decoder.Get();
				Hear.model_config.transducer.joiner = Joiner.Get();
				Hear.model_config.tokens = Tokens.Get();
				Hear.model_config.num_threads = 2;
				Hear.model_config.provider = "cpu";
				Hear.model_config.model_type = "nemo_transducer";
				Hear.decoding_method = "greedy_search";
				E.Recognizer = E.Sherpa.SherpaOnnxCreateOfflineRecognizer(&Hear);
				SherpaOnnxOfflineTtsConfig Speak;
				FMemory::Memzero(Speak);
				Speak.model.kokoro.model = Voice.Get();
				Speak.model.kokoro.voices = Voices.Get();
				Speak.model.kokoro.tokens = VoiceTokens.Get();
				Speak.model.kokoro.length_scale = 1.f;
				Speak.model.num_threads = Threads;
				Speak.model.provider = "cpu";
				Speak.max_num_sentences = 1;
				E.Tts = E.Sherpa.SherpaOnnxCreateOfflineTts(&Speak);
				E.Phonemizer.Dir = Dir;
				E.Phonemizer.Need(0);
				const bool bGood = E.Recognizer && E.Tts && E.Sherpa.SherpaOnnxOfflineTtsSampleRate(E.Tts) == Rate;
				UE_LOG(LogPhysisDialogue, Log, TEXT("Speech engines %s in %.1f s"), bGood ? TEXT("ready") : TEXT("failed"), FPlatformTime::Seconds() - Began);
				E.Speech = bGood ? 2 : 3;
			});
		}
		if (E.Server == 5 && FPlatformTime::Seconds() - E.ServerStarted > 30.0)
		{
			// A failed start is tried again, but not at once.
			E.Server = 0;
		}
		if (E.Server == 0)
		{
			// One may be running already: left by an editor session, or by a game that did not close cleanly.
			E.Server = 1;
			E.NextHealth = 0.0;
		}
	}

	void StartServer()
	{
		FEngines& E = Engines();
#if PLATFORM_WINDOWS
		const FString Exe = BinDir() / TEXT("llama/llama-server.exe");
#else
		const FString Exe = BinDir() / TEXT("llama/llama-server");
		chmod(TCHAR_TO_UTF8(*Exe), 0755);
#endif
		FString Args = FString::Printf(TEXT("-m \"%s\" --host 127.0.0.1 --port %d -c 4096 -np 1 -ngl %s -t %d --no-webui --offline --reasoning-budget 0 --jinja --sleep-idle-seconds %d"),
			*(E.Dir / TEXT("models/llm") / Owner->Model), Owner->Port, *Owner->GpuLayers, FMath::Clamp(Owner->Threads, 1, 32), FMath::Max(60, Owner->IdleSeconds));
		Args += FString::Printf(TEXT(" --log-file \"%s\""), *FPaths::ConvertRelativePathToFull(FPaths::ProjectLogDir() / TEXT("PhysisDialogueServer.log")));
		if (Owner->GpuLayers == TEXT("0"))
		{
			Args += TEXT(" --device none");
		}
		const FString WorkDir = E.Dir / TEXT("models/llm");
		E.ServerProcess = FPlatformProcess::CreateProc(*Exe, *Args, false, true, true, nullptr, 0, *WorkDir, nullptr);
		if (!E.ServerProcess.IsValid())
		{
			UE_LOG(LogPhysisDialogue, Warning, TEXT("The language server did not start: %s"), *Exe);
			E.ServerStarted = FPlatformTime::Seconds();
			E.Server = 5;
			return;
		}
		UE_LOG(LogPhysisDialogue, Log, TEXT("Language server started: %s %s"), *Exe, *Args);
		E.Server = 2;
		E.ServerStarted = FPlatformTime::Seconds();
	}

	void CheckHealth()
	{
		FEngines& E = Engines();
		const double Now = FPlatformTime::Seconds();
		if (E.bHealthPending || Now < E.NextHealth)
		{
			return;
		}
		E.bHealthPending = true;
		E.NextHealth = Now + 0.5;
		const TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Health = FHttpModule::Get().CreateRequest();
		Health->SetURL(Url(TEXT("/health")));
		Health->SetVerb(TEXT("GET"));
		Health->SetTimeout(3.f);
		TWeakObjectPtr<UPhysisDialogueSubsystem> Weak(Owner);
		Health->OnProcessRequestComplete().BindLambda([Weak](FHttpRequestPtr, FHttpResponsePtr Response, bool bConnected)
		{
			FEngines& E = Engines();
			E.bHealthPending = false;
			const bool bGood = bConnected && Response.IsValid() && Response->GetResponseCode() == 200;
			if (bGood && (E.Server == 1 || E.Server == 2))
			{
				UE_LOG(LogPhysisDialogue, Log, TEXT("Language server is answering"));
				E.Server = 3;
			}
			else if (!bGood && E.Server == 1 && Weak.IsValid() && Weak->Impl)
			{
				Weak->Impl->StartServer();
			}
			else if (!bGood && E.Server == 2)
			{
				const bool bGone = E.ServerProcess.IsValid() && !FPlatformProcess::IsProcRunning(E.ServerProcess);
				if (bGone || FPlatformTime::Seconds() - E.ServerStarted > ServerStartLimit)
				{
					UE_LOG(LogPhysisDialogue, Warning, TEXT("The language server %s"), bGone ? TEXT("stopped while starting") : TEXT("did not answer in time"));
					StopServer();
					E.Server = 5;
				}
			}
		});
		Health->ProcessRequest();
	}

	TSharedRef<FJsonObject> Message(const TCHAR* Role, const FString& Content) const
	{
		const TSharedRef<FJsonObject> Object = MakeShared<FJsonObject>();
		Object->SetStringField(TEXT("role"), Role);
		Object->SetStringField(TEXT("content"), Content);
		return Object;
	}

	FString Body(const FString& Prompt, const TArray<TPair<FString, FString>>* Earlier, const FString& Said, bool bStream, int32 Tokens) const
	{
		TArray<TSharedPtr<FJsonValue>> Messages;
		Messages.Add(MakeShared<FJsonValueObject>(Message(TEXT("system"), Prompt)));
		if (Earlier)
		{
			for (const TPair<FString, FString>& Exchange : *Earlier)
			{
				Messages.Add(MakeShared<FJsonValueObject>(Message(TEXT("user"), Exchange.Key)));
				Messages.Add(MakeShared<FJsonValueObject>(Message(TEXT("assistant"), Exchange.Value)));
			}
		}
		Messages.Add(MakeShared<FJsonValueObject>(Message(TEXT("user"), Said)));
		const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
		Root->SetArrayField(TEXT("messages"), Messages);
		Root->SetBoolField(TEXT("stream"), bStream);
		Root->SetNumberField(TEXT("max_tokens"), Tokens);
		Root->SetNumberField(TEXT("temperature"), Owner->Temperature);
		Root->SetNumberField(TEXT("top_p"), 0.9);
		Root->SetBoolField(TEXT("cache_prompt"), true);
		Root->SetStringField(TEXT("reasoning_effort"), TEXT("none"));
		const TSharedRef<FJsonObject> Template = MakeShared<FJsonObject>();
		Template->SetBoolField(TEXT("enable_thinking"), false);
		Root->SetObjectField(TEXT("chat_template_kwargs"), Template);
		FString Out;
		FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Out));
		return Out;
	}

	/**
	 * Has the server read a person's prompt ahead of the first question, so that question is answered at once.
	 * The first such request after the server starts is also its warm-up (the graphics card's first run is slow).
	 */
	void Prime()
	{
		FEngines& E = Engines();
		if (E.bWarmPending || E.Server < 3)
		{
			return;
		}
		FString Prompt = bOpen ? Person.Prompt : FString();
		if (Prompt.IsEmpty())
		{
			// Nobody is being spoken with: only the warm-up is wanted, with anyone's prompt.
			if (E.Server == 4)
			{
				bPrimeDue = false;
				return;
			}
			if (E.People.IsEmpty())
			{
				E.Server = 4;
				return;
			}
			Prompt = E.People.CreateConstIterator()->Value.Prompt;
		}
		bPrimeDue = false;
		E.bWarmPending = true;
		const TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Warmup = FHttpModule::Get().CreateRequest();
		Warmup->SetURL(Url(TEXT("/v1/chat/completions")));
		Warmup->SetVerb(TEXT("POST"));
		Warmup->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
		Warmup->SetTimeout(240.f);
		Warmup->SetContentAsString(Body(Prompt, nullptr, TEXT("Hello."), false, 1));
		const double Began = FPlatformTime::Seconds();
		Warmup->OnProcessRequestComplete().BindLambda([Began](FHttpRequestPtr, FHttpResponsePtr Response, bool bConnected)
		{
			FEngines& E = Engines();
			E.bWarmPending = false;
			if (bConnected && Response.IsValid() && Response->GetResponseCode() == 200)
			{
				if (E.Server == 3)
				{
					UE_LOG(LogPhysisDialogue, Log, TEXT("Language server warmed up in %.1f s"), FPlatformTime::Seconds() - Began);
					E.Server = 4;
				}
			}
			else if (E.Server == 3)
			{
				UE_LOG(LogPhysisDialogue, Warning, TEXT("The language server's first answer failed (%d)"), Response.IsValid() ? Response->GetResponseCode() : 0);
				E.Server = 5;
			}
		});
		Warmup->ProcessRequest();
	}

	// ------------------------------------------------------------ a conversation

	bool Open(const FString& Key, float InVolume)
	{
		Close();
		if (!Owner->bEnabled || !FilesPresent())
		{
			return false;
		}
		Warm();
		const UWorld* World = Owner->GetWorld();
		// L_Conclave is "conclave" in people.json.
		FString Map = World ? UGameplayStatics::GetCurrentLevelName(World, true).ToLower() : FString();
		Map.RemoveFromStart(TEXT("l_"));
		const FPerson* Found = Engines().People.Find(Map + TEXT(":") + Key);
		if (!Found || Found->Voice.IsEmpty())
		{
			return false;
		}
		Person = *Found;
		PersonId = Map + TEXT(":") + Person.Speaker;
		Volume = InVolume;
		bOpen = true;
		Talk = Ready;
		Heard.Reset();
		Reply.Reset();
		bPrimeDue = true;
		return true;
	}

	void Close()
	{
		Cancel();
		bHeld = false;
		bListening = false;
		CloseMic();
		if (Owner->Speaker)
		{
			Owner->Speaker->Stop();
			Owner->Speaker->DestroyComponent();
			Owner->Speaker = nullptr;
		}
		bOpen = false;
		bPrimeDue = false;
		Talk = Ready;
		Heard.Reset();
		Reply.Reset();
	}

	/** Stops the answer in flight: the request, Kokoro's queue (by turn number) and what is sounding. */
	void Cancel()
	{
		++Turn;
		if (Request.IsValid())
		{
			Request->OnProcessRequestComplete().Unbind();
			Request->CancelRequest();
			Request.Reset();
		}
		{
			FScopeLock Lock(&StreamLock);
			StreamBytes.Reset();
		}
		LineBytes.Reset();
		Unspoken.Reset();
		bStreamDone = true;
		bHearing = false;
		Synth = 0;
		PlayEnd = 0.0;
		Fx.Reset();
		if (Owner->Wave)
		{
			Owner->Wave->ResetAudio();
		}
	}

	void CloseMic()
	{
		if (Capture.IsValid())
		{
			Capture->AbortStream();
			Capture->CloseStream();
			Capture.Reset();
		}
	}

	bool OpenMic()
	{
		if (Capture.IsValid() || bMicFailed)
		{
			return Capture.IsValid();
		}
		FModuleManager::Get().LoadModule(TEXT("AudioCapture"));
		Capture = MakeUnique<Audio::FAudioCapture>();
		// The system's default microphone, unless the Microphone setting names another: part of a device's name, or
		// "!part" for the first device whose name does not hold it (a way round a Bluetooth headset's microphone).
		Audio::FAudioCaptureDeviceParams Params;
		const FString& Wanted = Owner->Microphone;
		if (!Wanted.IsEmpty())
		{
			TArray<Audio::FCaptureDeviceInfo> Devices;
			Capture->GetCaptureDevicesAvailable(Devices);
			const bool bAvoid = Wanted.StartsWith(TEXT("!"));
			const FString Part = bAvoid ? Wanted.RightChop(1) : Wanted;
			for (int32 Index = 0; Index < Devices.Num(); ++Index)
			{
				UE_LOG(LogPhysisDialogue, Log, TEXT("Microphone %d: %s"), Index, *Devices[Index].DeviceName);
				if (Params.DeviceIndex == INDEX_NONE && Devices[Index].DeviceName.Contains(Part) != bAvoid)
				{
					Params.DeviceIndex = Index;
				}
			}
		}
		Audio::FCaptureDeviceInfo Info;
		if (!Capture->GetCaptureDeviceInfo(Info, Params.DeviceIndex))
		{
			UE_LOG(LogPhysisDialogue, Warning, TEXT("No microphone"));
			Capture.Reset();
			bMicFailed = true;
			return false;
		}
		const bool bOpened = Capture->OpenAudioCaptureStream(Params,
			[this](const void* Audio, int32 Frames, int32 Channels, int32 SampleRate, double, bool)
			{
				if (!bListening || Channels < 1)
				{
					return;
				}
				const float* Samples = static_cast<const float*>(Audio);
				float Peak = 0.f;
				FScopeLock Lock(&MicLock);
				MicRate = SampleRate;
				if (Mic.Num() > SampleRate * MaxListen)
				{
					return;
				}
				for (int32 Frame = 0; Frame < Frames; ++Frame)
				{
					float Mixed = 0.f;
					for (int32 Channel = 0; Channel < Channels; ++Channel)
					{
						Mixed += Samples[Frame * Channels + Channel];
					}
					Mixed /= Channels;
					Peak = FMath::Max(Peak, FMath::Abs(Mixed));
					Mic.Add(Mixed);
				}
				Level = FMath::Max(Peak, Level.load() * 0.8f);
			}, 1024);
		if (!bOpened || !Capture->StartStream())
		{
			UE_LOG(LogPhysisDialogue, Warning, TEXT("The microphone %s did not open"), *Info.DeviceName);
			Capture.Reset();
			bMicFailed = true;
			return false;
		}
		UE_LOG(LogPhysisDialogue, Log, TEXT("Microphone: %s"), *Info.DeviceName);
		return true;
	}

	void Listen(bool bNowHeld)
	{
		if (bNowHeld == bHeld)
		{
			return;
		}
		bHeld = bNowHeld;
		if (!bOpen || State() < Ready)
		{
			return;
		}
		if (bHeld)
		{
			Cancel();
			Reply.Reset();
			if (!OpenMic())
			{
				Heard = TEXT("(No microphone was found.)");
				Talk = Ready;
				return;
			}
			{
				FScopeLock Lock(&MicLock);
				Mic.Reset();
			}
			Level = 0.f;
			Heard.Reset();
			ListenStart = FPlatformTime::Seconds();
			bListening = true;
			Talk = Listening;
		}
		else if (Talk == Listening)
		{
			bListening = false;
			TArray<float> Recorded;
			int32 RecordedRate;
			{
				FScopeLock Lock(&MicLock);
				Recorded = MoveTemp(Mic);
				Mic.Reset();
				RecordedRate = MicRate;
			}
			// The microphone stays open until the talk ends (Close): a Bluetooth headset takes about a second to
			// change mode when its microphone opens, which would cost the first words of every question.
			if (Recorded.Num() < RecordedRate * MinListen)
			{
				Talk = Ready;
				return;
			}
			Recognise(MoveTemp(Recorded), RecordedRate);
		}
	}

	/** Sends a recording to the recogniser and asks the person what it heard. */
	void Recognise(TArray<float>&& Recorded, int32 RecordedRate)
	{
		if (!bOpen || State() < Ready)
		{
			return;
		}
		Talk = Thinking;
		bHearing = true;
		if (CVarPhysisDialogueDump.GetValueOnGameThread() > 0)
		{
			TArray<int16> Wav;
			Wav.Reserve(Recorded.Num());
			for (const float Sample : Recorded)
			{
				Wav.Add(static_cast<int16>(FMath::Clamp(Sample, -1.f, 1.f) * 32767.f));
			}
			WriteWav(FPaths::ProjectSavedDir() / TEXT("Dialogue/question.wav"), Wav, RecordedRate);
		}
		const int32 ThisTurn = Turn;
		TWeakObjectPtr<UPhysisDialogueSubsystem> Weak(Owner);
		Engines().Pipe.Launch(UE_SOURCE_LOCATION, [Weak, ThisTurn, Recorded = MoveTemp(Recorded), RecordedRate]()
		{
			FEngines& E = Engines();
			FString Text;
			if (const SherpaOnnxOfflineStream* Stream = E.Sherpa.SherpaOnnxCreateOfflineStream(E.Recognizer))
			{
				E.Sherpa.SherpaOnnxAcceptWaveformOffline(Stream, RecordedRate, Recorded.GetData(), Recorded.Num());
				E.Sherpa.SherpaOnnxDecodeOfflineStream(E.Recognizer, Stream);
				if (const SherpaOnnxOfflineRecognizerResult* Result = E.Sherpa.SherpaOnnxGetOfflineStreamResult(Stream))
				{
					Text = FString(UTF8_TO_TCHAR(Result->text)).TrimStartAndEnd();
					E.Sherpa.SherpaOnnxDestroyOfflineRecognizerResult(Result);
				}
				E.Sherpa.SherpaOnnxDestroyOfflineStream(Stream);
			}
			AsyncTask(ENamedThreads::GameThread, [Weak, ThisTurn, Text]()
			{
				if (Weak.IsValid() && Weak->Impl && Weak->Impl->Turn == ThisTurn && Weak->Impl->bOpen)
				{
					Weak->Impl->Ask(Text);
				}
			});
		});
	}

	void Ask(const FString& Said)
	{
		if (!bOpen || State() < Ready)
		{
			return;
		}
		Cancel();
		Reply.Reset();
		Heard = Said;
		if (Said.Len() < 2)
		{
			Heard = TEXT("(Nothing was heard.)");
			Talk = Ready;
			return;
		}
		Talk = Thinking;
		Asked = Said;
		bStreamDone = false;
		Dump.Reset();
		Fx = MakeShared<FVoiceFx, ESPMode::ThreadSafe>(KindOf(Person.Kind));
		EnsureSpeaker();
		const int32 ThisTurn = Turn;
		TWeakObjectPtr<UPhysisDialogueSubsystem> Weak(Owner);
		const TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Answer = FHttpModule::Get().CreateRequest();
		Answer->SetURL(Url(TEXT("/v1/chat/completions")));
		Answer->SetVerb(TEXT("POST"));
		Answer->SetHeader(TEXT("Content-Type"), TEXT("application/json"));
		Answer->SetTimeout(120.f);
		Answer->SetContentAsString(Body(Person.Prompt, Memory.Find(PersonId), Said, true, FMath::Clamp(Owner->MaxTokens, 16, 400)));
		// The bytes arrive on the HTTP thread and are read on the game thread's tick.
		FHttpRequestStreamDelegateV2 OnBytes;
		OnBytes.BindLambda([this, Weak, ThisTurn](void* Bytes, int64& Length)
		{
			if (Weak.IsValid() && Weak->Impl == this)
			{
				FScopeLock Lock(&StreamLock);
				if (Turn == ThisTurn)
				{
					StreamBytes.Append(static_cast<const uint8*>(Bytes), static_cast<int32>(Length));
				}
			}
		});
		Answer->SetResponseBodyReceiveStreamDelegateV2(OnBytes);
		Answer->OnProcessRequestComplete().BindLambda([Weak, ThisTurn](FHttpRequestPtr, FHttpResponsePtr Response, bool bConnected)
		{
			if (Weak.IsValid() && Weak->Impl && Weak->Impl->Turn == ThisTurn)
			{
				Weak->Impl->Drain();
				Weak->Impl->Finish(bConnected && Response.IsValid() && Response->GetResponseCode() == 200);
			}
		});
		Request = Answer;
		Answer->ProcessRequest();
	}

	/** Reads the answer's stream: lines of "data: {json}" whose choices[0].delta.content is the next piece of text. */
	void Drain()
	{
		TArray<uint8> Bytes;
		{
			FScopeLock Lock(&StreamLock);
			Bytes = MoveTemp(StreamBytes);
			StreamBytes.Reset();
		}
		for (const uint8 Byte : Bytes)
		{
			if (Byte != '\n')
			{
				LineBytes.Add(Byte);
				continue;
			}
			const FUTF8ToTCHAR Converted(reinterpret_cast<const ANSICHAR*>(LineBytes.GetData()), LineBytes.Num());
			FString Line(Converted.Length(), Converted.Get());
			LineBytes.Reset();
			Line.TrimStartAndEndInline();
			if (!Line.RemoveFromStart(TEXT("data:")))
			{
				continue;
			}
			Line.TrimStartInline();
			TSharedPtr<FJsonObject> Event;
			if (Line == TEXT("[DONE]") || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Line), Event) || !Event.IsValid())
			{
				continue;
			}
			const TArray<TSharedPtr<FJsonValue>>* Choices = nullptr;
			if (Event->TryGetArrayField(TEXT("choices"), Choices) && Choices->Num() > 0)
			{
				const TSharedPtr<FJsonObject> Choice = (*Choices)[0]->AsObject();
				const TSharedPtr<FJsonObject>* Delta = nullptr;
				FString Piece;
				if (Choice.IsValid() && Choice->TryGetObjectField(TEXT("delta"), Delta) && (*Delta)->TryGetStringField(TEXT("content"), Piece))
				{
					Heed(Piece);
				}
			}
		}
	}

	/** Adds a piece of the answer, and sends each finished sentence to Kokoro. */
	void Heed(const FString& Piece)
	{
		Reply = Tidy(Reply + Piece);
		// A model may begin with the speaker's name as a label.
		if (Reply.Len() < Person.Speaker.Len() + 3 && Reply.StartsWith(Person.Speaker + TEXT(":")))
		{
			Reply.Reset();
			Unspoken.Reset();
			return;
		}
		Unspoken += Piece;
		for (int32 At = MinSentence; At < Unspoken.Len() - 1; ++At)
		{
			const TCHAR Char = Unspoken[At];
			if ((Char == TEXT('.') || Char == TEXT('!') || Char == TEXT('?') || Char == TEXT('\u2026')) && FChar::IsWhitespace(Unspoken[At + 1]))
			{
				Speak(Unspoken.Left(At + 1));
				Unspoken.RightChopInline(At + 1);
				At = MinSentence - 1;
			}
		}
	}

	void Finish(bool bGood)
	{
		Request.Reset();
		if (bStreamDone)
		{
			return;
		}
		bStreamDone = true;
		if (!Unspoken.TrimStartAndEnd().IsEmpty())
		{
			Speak(Unspoken);
		}
		Unspoken.Reset();
		Reply.TrimStartAndEndInline();
		if (!bGood || Reply.IsEmpty())
		{
			UE_LOG(LogPhysisDialogue, Warning, TEXT("No answer from the language server"));
			Reply = TEXT("(No answer came. Try again.)");
			Talk = Ready;
			return;
		}
		UE_LOG(LogPhysisDialogue, Log, TEXT("%s | Physis: %s | %s: %s"), *PersonId, *Asked, *Person.Speaker, *Reply);
		TArray<TPair<FString, FString>>& Past = Memory.FindOrAdd(PersonId);
		Past.Emplace(Asked, Reply);
		while (Past.Num() > FMath::Max(0, Owner->Remember))
		{
			Past.RemoveAt(0);
		}
		// The room's ring after the last word.
		Voice(FString(), true);
	}

	void Speak(const FString& Sentence)
	{
		const FString Clean = Tidy(Sentence).TrimStartAndEnd();
		if (!Clean.IsEmpty())
		{
			Voice(Clean, false);
		}
	}

	void Voice(const FString& Sentence, bool bTail)
	{
		if (!Fx.IsValid())
		{
			return;
		}
		++Synth;
		const int32 ThisTurn = Turn;
		const int32 Accent = Person.Voice.StartsWith(TEXT("b")) ? 0 : 1;
		const int32 Sid = VoiceId(Person.Voice);
		const TSharedPtr<FVoiceFx, ESPMode::ThreadSafe> Effects = Fx;
		TWeakObjectPtr<UPhysisDialogueSubsystem> Weak(Owner);
		Engines().Pipe.Launch(UE_SOURCE_LOCATION, [Weak, ThisTurn, Accent, Sid, Effects, Sentence, bTail]()
		{
			FEngines& E = Engines();
			TArray<float> Samples;
			// The turn number is only read here: a stale sentence costs a moment of Kokoro at worst.
			if (bTail)
			{
				Effects->Tail(Samples);
			}
			else
			{
				E.Phonemizer.Need(Accent);
				const FString Phonemes = E.Phonemizer.Text(Sentence, Accent).Left(500);
				TArray<int32> Codes;
				Codes.Reserve(Phonemes.Len());
				for (const TCHAR Char : Phonemes)
				{
					Codes.Add(static_cast<int32>(Char));
				}
				if (Codes.Num() > 0)
				{
					const int32 Count = Codes.Num();
					SherpaOnnxGenerationConfig Config;
					FMemory::Memzero(Config);
					Config.sid = Sid;
					Config.speed = Effects->Kind.Speed;
					Config.silence_scale = 0.2f;
					Config.phoneme_codepoints = Codes.GetData();
					Config.phoneme_codepoints_lens = &Count;
					Config.phoneme_codepoints_num_sentences = 1;
					if (const SherpaOnnxGeneratedAudio* Audio = E.Sherpa.SherpaOnnxOfflineTtsGenerateWithConfig(E.Tts, "", &Config, nullptr, nullptr))
					{
						Samples.Append(Audio->samples, Audio->n);
						E.Sherpa.SherpaOnnxDestroyOfflineTtsGeneratedAudio(Audio);
						Effects->Sentence(Samples);
					}
				}
			}
			TArray<int16> Pcm;
			Pcm.SetNumUninitialized(Samples.Num());
			for (int32 Index = 0; Index < Samples.Num(); ++Index)
			{
				Pcm[Index] = static_cast<int16>(FMath::Clamp(Samples[Index], -1.f, 1.f) * 32767.f);
			}
			AsyncTask(ENamedThreads::GameThread, [Weak, ThisTurn, Pcm = MoveTemp(Pcm)]()
			{
				if (Weak.IsValid() && Weak->Impl && Weak->Impl->Turn == ThisTurn)
				{
					Weak->Impl->Play(Pcm);
				}
			});
		});
	}

	void EnsureSpeaker()
	{
		UWorld* World = Owner->GetWorld();
		if (!World)
		{
			return;
		}
		if (!Owner->Wave)
		{
			Owner->Wave = NewObject<USoundWaveProcedural>(Owner);
			Owner->Wave->SetSampleRate(Rate);
			Owner->Wave->NumChannels = 1;
			Owner->Wave->Duration = INDEFINITELY_LOOPING_DURATION;
			Owner->Wave->SoundGroup = SOUNDGROUP_Voice;
			Owner->Wave->bLooping = false;
		}
		if (!Owner->Speaker || Owner->Speaker->GetWorld() != World)
		{
			Owner->Speaker = UGameplayStatics::CreateSound2D(World, Owner->Wave, Volume, 1.f, 0.f, nullptr, false, false);
			if (Owner->Speaker)
			{
				// Conversations pause the game; interface sounds play on.
				Owner->Speaker->bIsUISound = true;
			}
		}
		if (Owner->Speaker && !Owner->Speaker->IsPlaying())
		{
			Owner->Speaker->Play();
		}
	}

	void Play(const TArray<int16>& Pcm)
	{
		Synth = FMath::Max(0, Synth - 1);
		if (Pcm.Num() == 0 || !Owner->Wave)
		{
			return;
		}
		EnsureSpeaker();
		Owner->Wave->QueueAudio(reinterpret_cast<const uint8*>(Pcm.GetData()), Pcm.Num() * sizeof(int16));
		const double Now = FPlatformTime::Seconds();
		PlayEnd = FMath::Max(PlayEnd, Now) + static_cast<double>(Pcm.Num()) / Rate;
		if (Talk == Thinking)
		{
			Talk = Speaking;
		}
		if (CVarPhysisDialogueDump.GetValueOnGameThread() > 0)
		{
			Dump.Append(Pcm);
		}
	}

	bool Tick()
	{
		FEngines& E = Engines();
		if (E.Server == 1 || E.Server == 2)
		{
			CheckHealth();
		}
		if (E.Server == 3 || (E.Server == 4 && bPrimeDue))
		{
			Prime();
		}
		if (bOpen)
		{
			if (!bStreamDone)
			{
				Drain();
			}
			if (Talk == Listening && FPlatformTime::Seconds() - ListenStart > MaxListen)
			{
				Listen(false);
			}
			if ((Talk == Speaking || Talk == Thinking) && bStreamDone && !bHearing && Synth == 0 && FPlatformTime::Seconds() >= PlayEnd)
			{
				Talk = Ready;
				if (Dump.Num() > 0)
				{
					WriteWav(FPaths::ProjectSavedDir() / TEXT("Dialogue/answer.wav"), Dump, Rate);
					Dump.Reset();
				}
			}
		}
		return true;
	}
};

// ---------------------------------------------------------------- the subsystem

void UPhysisDialogueSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FEngines& E = Engines();
	if (E.Dir.IsEmpty())
	{
		E.Dir = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir() / TEXT("Dialogue"));
		FCoreDelegates::OnEnginePreExit.AddStatic(&PhysisDialogue::StopServer);
	}
	Impl = new FPhysisDialogueImpl();
	Impl->Owner = this;
	Impl->TickHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateWeakLambda(this, [this](float)
	{
		return Impl ? Impl->Tick() : false;
	}));
}

void UPhysisDialogueSubsystem::Deinitialize()
{
	if (Impl)
	{
		FTSTicker::GetCoreTicker().RemoveTicker(Impl->TickHandle);
		Impl->Close();
		delete Impl;
		Impl = nullptr;
	}
	Super::Deinitialize();
}

bool UPhysisDialogueSubsystem::Tick(float)
{
	return Impl ? Impl->Tick() : false;
}

void UPhysisDialogueSubsystem::Warm()
{
	if (Impl)
	{
		Impl->Warm();
	}
}

bool UPhysisDialogueSubsystem::Open(const FString& Key, float Volume)
{
	return Impl && Impl->Open(Key, Volume);
}

void UPhysisDialogueSubsystem::Close()
{
	if (Impl)
	{
		Impl->Close();
	}
}

void UPhysisDialogueSubsystem::Listen(bool bHeld)
{
	if (Impl)
	{
		Impl->Listen(bHeld);
	}
}

void UPhysisDialogueSubsystem::Say(const FString& Text)
{
	if (Impl)
	{
		Impl->Ask(Text.TrimStartAndEnd());
	}
}

void UPhysisDialogueSubsystem::Hear(const FString& WavFile)
{
	// A plain 16-bit mono PCM file with the usual 44-byte header, as this system's own dumps are.
	TArray<uint8> Bytes;
	if (!Impl || !FFileHelper::LoadFileToArray(Bytes, *WavFile) || Bytes.Num() < 46)
	{
		return;
	}
	int32 FileRate = 0;
	FMemory::Memcpy(&FileRate, Bytes.GetData() + 24, 4);
	TArray<float> Samples;
	Samples.Reserve((Bytes.Num() - 44) / 2);
	for (int32 At = 44; At + 1 < Bytes.Num(); At += 2)
	{
		int16 Sample;
		FMemory::Memcpy(&Sample, Bytes.GetData() + At, 2);
		Samples.Add(Sample / 32768.f);
	}
	Impl->Cancel();
	Impl->Reply.Reset();
	Impl->Heard.Reset();
	Impl->Recognise(MoveTemp(Samples), FileRate);
}

int32 UPhysisDialogueSubsystem::GetState() const
{
	return Impl ? Impl->State() : 0;
}

FString UPhysisDialogueSubsystem::GetHeard() const
{
	return Impl ? Impl->Heard : FString();
}

FString UPhysisDialogueSubsystem::GetReply() const
{
	return Impl ? Impl->Reply : FString();
}

float UPhysisDialogueSubsystem::GetLevel() const
{
	return Impl ? FMath::Clamp(Impl->Level.load() * 3.f, 0.f, 1.f) : 0.f;
}

bool UPhysisDialogueSubsystem::IsOpen() const
{
	return Impl && Impl->bOpen;
}

// ---------------------------------------------------------------- Blueprints and the console

static UPhysisDialogueSubsystem* DialogueOf(const UObject* WorldContextObject)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContextObject, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* Instance = World ? World->GetGameInstance() : nullptr;
	return Instance ? Instance->GetSubsystem<UPhysisDialogueSubsystem>() : nullptr;
}

void UPhysisDialogueLibrary::DialogueWarm(const UObject* WorldContextObject)
{
	if (UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject))
	{
		Dialogue->Warm();
	}
}

bool UPhysisDialogueLibrary::DialogueOpen(const UObject* WorldContextObject, const FString& Key, float Volume)
{
	UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue && Dialogue->Open(Key, Volume);
}

void UPhysisDialogueLibrary::DialogueClose(const UObject* WorldContextObject)
{
	if (UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject))
	{
		Dialogue->Close();
	}
}

void UPhysisDialogueLibrary::DialogueListen(const UObject* WorldContextObject, bool bHeld)
{
	if (UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject))
	{
		Dialogue->Listen(bHeld);
	}
}

void UPhysisDialogueLibrary::DialogueSay(const UObject* WorldContextObject, const FString& Text)
{
	if (UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject))
	{
		Dialogue->Say(Text);
	}
}

int32 UPhysisDialogueLibrary::DialogueState(const UObject* WorldContextObject)
{
	const UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue ? Dialogue->GetState() : 0;
}

FString UPhysisDialogueLibrary::DialogueHeard(const UObject* WorldContextObject)
{
	const UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue ? Dialogue->GetHeard() : FString();
}

FString UPhysisDialogueLibrary::DialogueReply(const UObject* WorldContextObject)
{
	const UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue ? Dialogue->GetReply() : FString();
}

float UPhysisDialogueLibrary::DialogueLevel(const UObject* WorldContextObject)
{
	const UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue ? Dialogue->GetLevel() : 0.f;
}

FString UPhysisDialogueLibrary::DialogueWrap(const FString& Text, int32 Width, int32 MaxLines)
{
	TArray<FString> Words;
	Text.ParseIntoArrayWS(Words);
	TArray<FString> Lines;
	FString Line;
	for (const FString& Word : Words)
	{
		if (!Line.IsEmpty() && Line.Len() + 1 + Word.Len() > Width)
		{
			Lines.Add(MoveTemp(Line));
			Line.Reset();
		}
		Line += (Line.IsEmpty() ? TEXT("") : TEXT(" ")) + Word;
	}
	if (!Line.IsEmpty())
	{
		Lines.Add(MoveTemp(Line));
	}
	if (MaxLines > 0 && Lines.Num() > MaxLines)
	{
		Lines.RemoveAt(0, Lines.Num() - MaxLines);
	}
	return FString::Join(Lines, TEXT("~"));
}

bool UPhysisDialogueLibrary::DialogueIsOpen(const UObject* WorldContextObject)
{
	const UPhysisDialogueSubsystem* Dialogue = DialogueOf(WorldContextObject);
	return Dialogue && Dialogue->IsOpen();
}

// physis.Dialogue Warm | Open <Key> | Say <words...> | Close | Status: the conversation system without the HUD or a microphone.
static FAutoConsoleCommandWithWorldAndArgs GPhysisDialogueCommand(
	TEXT("physis.Dialogue"),
	TEXT("Warm | Open <Key> | Say <words> | Hear <16-bit mono wav> | Close | Status. Drives spoken conversations by hand; Status logs the state, what was heard and the answer."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UPhysisDialogueSubsystem* Dialogue = DialogueOf(World);
		if (!Dialogue || Args.Num() == 0)
		{
			return;
		}
		if (Args[0] == TEXT("Warm"))
		{
			Dialogue->Warm();
		}
		else if (Args[0] == TEXT("Open") && Args.Num() > 1)
		{
			UE_LOG(LogPhysisDialogue, Log, TEXT("Open %s: %s"), *Args[1], Dialogue->Open(Args[1], 1.f) ? TEXT("yes") : TEXT("no such person here, or off"));
		}
		else if (Args[0] == TEXT("Say") && Args.Num() > 1)
		{
			TArray<FString> Words = Args;
			Words.RemoveAt(0);
			Dialogue->Say(FString::Join(Words, TEXT(" ")));
		}
		else if (Args[0] == TEXT("Hear") && Args.Num() > 1)
		{
			TArray<FString> Words = Args;
			Words.RemoveAt(0);
			Dialogue->Hear(FString::Join(Words, TEXT(" ")));
		}
		else if (Args[0] == TEXT("Close"))
		{
			Dialogue->Close();
		}
		UE_LOG(LogPhysisDialogue, Log, TEXT("State %d | heard: %s | answer: %s"), Dialogue->GetState(), *Dialogue->GetHeard(), *Dialogue->GetReply());
	}));
