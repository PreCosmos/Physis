#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "PhysisDialogueSubsystem.generated.h"

class UAudioComponent;
class USoundWaveProcedural;
struct FPhysisDialogueImpl;

/**
 * Spoken conversations with people, all on the player's own machine. The player holds a key and speaks; the words
 * are recognised (sherpa-onnx), a small language model answers as that person (llama-server, a child process on
 * 127.0.0.1), and the answer is spoken in the person's own Kokoro voice (sherpa-onnx) sentence by sentence.
 *
 * What a person is and knows comes from Content/Dialogue/people.json (Tools/dialogue/build_people.py, from the
 * levels' authored lines). The model only ever returns speech: it cannot give items, set objectives or change
 * state. With the engines or models missing, or no microphone, the subsystem reports Off and the authored
 * conversation is all there is.
 *
 * Blueprints use UPhysisDialogueLibrary below. States: 0 Off, 1 Loading, 2 Ready, 3 Listening, 4 Thinking,
 * 5 Speaking.
 */
UCLASS(Config = Game)
class PHYSIS_API UPhysisDialogueSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Off switch for the whole feature. */
	UPROPERTY(Config)
	bool bEnabled = true;

	/** The language model, a GGUF file in Content/Dialogue/models/llm. */
	UPROPERTY(Config)
	FString Model = TEXT("gemma-4-E4B-it-Q4_K_M.gguf");

	/** Layers of the model kept on the graphics card: "all", "auto" or a number ("0" is the processor alone, slow). */
	UPROPERTY(Config)
	FString GpuLayers = TEXT("all");

	/** Processor threads for the language model and for Kokoro. */
	UPROPERTY(Config)
	int32 Threads = 4;

	/** Local port of the language server. */
	UPROPERTY(Config)
	int32 Port = 18431;

	/** Longest answer, in model tokens (about three short sentences). */
	UPROPERTY(Config)
	int32 MaxTokens = 90;

	UPROPERTY(Config)
	float Temperature = 0.6f;

	/** The language server frees its memory after this many seconds without a conversation. */
	UPROPERTY(Config)
	int32 IdleSeconds = 600;

	/** Exchanges remembered per person, for as long as the game runs. */
	UPROPERTY(Config)
	int32 Remember = 6;

	/**
	 * Which microphone: empty for the system's default, part of a device's name, or "!part" for the first device
	 * whose name does not hold it. A Bluetooth headset's own microphone puts the headset in its telephone mode while
	 * it is open, which muffles everything heard: prefer another microphone where there is one.
	 */
	UPROPERTY(Config)
	FString Microphone;

	/** Starts the engines if they are not running (takes a while the first time; State is Loading meanwhile). */
	void Warm();
	/** Begins a conversation with the person whose BP_NPC Key this is, in the current level. False: no such person, or Off. */
	bool Open(const FString& Key, float Volume);
	void Close();
	/** Push-to-talk: true while the key is held. Speaking over the person cuts them off. */
	void Listen(bool bHeld);
	/** Says Text to the person as if it had been spoken and recognised (tests, and a typed path later). */
	void Say(const FString& Text);
	/** Has the recogniser hear a recorded question (a 16-bit mono wav) in place of the microphone: tests. */
	void Hear(const FString& WavFile);

	int32 GetState() const;
	/** What the player was heard to say this turn. */
	FString GetHeard() const;
	/** The person's answer so far. */
	FString GetReply() const;
	/** Microphone level, 0 to 1, while listening. */
	float GetLevel() const;
	/** True while a conversation is open with a person the system knows. */
	bool IsOpen() const;

private:
	bool Tick(float DeltaSeconds);

	UPROPERTY(Transient)
	TObjectPtr<USoundWaveProcedural> Wave;

	UPROPERTY(Transient)
	TObjectPtr<UAudioComponent> Speaker;

	FPhysisDialogueImpl* Impl = nullptr;
	friend struct FPhysisDialogueImpl;
};

/** The conversation system for Blueprints (BP_NPC and the HUD's talk panel). */
UCLASS()
class PHYSIS_API UPhysisDialogueLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Starts loading the speech and language engines in the background. Safe to call often. */
	UFUNCTION(BlueprintCallable, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static void DialogueWarm(const UObject* WorldContextObject);

	/** Begins a spoken conversation with the person whose BP_NPC Key this is. Volume is the voice volume (1 = full). */
	UFUNCTION(BlueprintCallable, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static bool DialogueOpen(const UObject* WorldContextObject, const FString& Key, float Volume);

	UFUNCTION(BlueprintCallable, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static void DialogueClose(const UObject* WorldContextObject);

	/** Push-to-talk: call every frame of an open conversation with whether the talk key is down. */
	UFUNCTION(BlueprintCallable, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static void DialogueListen(const UObject* WorldContextObject, bool bHeld);

	/** Says Text to the person without the microphone. */
	UFUNCTION(BlueprintCallable, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static void DialogueSay(const UObject* WorldContextObject, const FString& Text);

	/** 0 Off, 1 Loading, 2 Ready, 3 Listening, 4 Thinking, 5 Speaking. */
	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static int32 DialogueState(const UObject* WorldContextObject);

	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static FString DialogueHeard(const UObject* WorldContextObject);

	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static FString DialogueReply(const UObject* WorldContextObject);

	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static float DialogueLevel(const UObject* WorldContextObject);

	/** Text as HUD lines joined by ~ (BP_PhysisHUD.DrawLines), at most Width characters each; with MaxLines above 0, only the last MaxLines. */
	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue")
	static FString DialogueWrap(const FString& Text, int32 Width, int32 MaxLines);

	UFUNCTION(BlueprintPure, Category = "Physis|Dialogue", meta = (WorldContext = "WorldContextObject"))
	static bool DialogueIsOpen(const UObject* WorldContextObject);
};
