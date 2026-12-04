#include "PhysisSteamStatsLibrary.h"

#include "Misc/CoreMisc.h"

#if PHYSIS_WITH_STEAM && defined(STEAM_SDK_INSTALLED)
#include "SteamSharedModule.h"
THIRD_PARTY_INCLUDES_START
#include <steam/steam_api.h>
THIRD_PARTY_INCLUDES_END
#define PHYSIS_STEAM_STATS 1
#else
#define PHYSIS_STEAM_STATS 0
#endif

DEFINE_LOG_CATEGORY_STATIC(LogPhysisSteamStats, Log, All);

int32 UPhysisSteamStatsLibrary::UnlockAchievement(const FString& ApiName)
{
#if PHYSIS_STEAM_STATS
	// Play-in-editor must never start Steam: that would attach the editor process to the app.
	if (ApiName.IsEmpty() || (GIsEditor && !IsRunningGame()) || !FSteamSharedModule::IsAvailable())
	{
		return 0;
	}
	// The handle starts the Steam client API if nothing has yet; the Steam Input subsystem and the online subsystem
	// keep their own for the whole game, so this one only covers the call.
	const TSharedPtr<FSteamClientInstanceHandler> Handle = FSteamSharedModule::Get().ObtainSteamClientInstanceHandle();
	ISteamUserStats* Stats = Handle.IsValid() ? SteamUserStats() : nullptr;
	if (Stats == nullptr)
	{
		return 0;
	}
	const FTCHARToUTF8 Name(*ApiName);
	bool bHad = false;
	// Since Steamworks 1.61 the client has the player's stats before the game starts: nothing to request first.
	if (!Stats->GetAchievement(Name.Get(), &bHad))
	{
		UE_LOG(LogPhysisSteamStats, Warning, TEXT("Steam does not know the achievement %s (is it published in Steamworks?)."), *ApiName);
		return 0;
	}
	if (bHad)
	{
		return 2;
	}
	if (!Stats->SetAchievement(Name.Get()))
	{
		UE_LOG(LogPhysisSteamStats, Warning, TEXT("Steam refused the achievement %s."), *ApiName);
		return 0;
	}
	Stats->StoreStats();
	UE_LOG(LogPhysisSteamStats, Log, TEXT("Achievement unlocked: %s"), *ApiName);
	return 1;
#else
	return 0;
#endif
}
