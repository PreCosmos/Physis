#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "PhysisSteamStatsLibrary.generated.h"

/** Steam achievements, straight through the Steamworks API (no online-subsystem configuration to keep in step). */
UCLASS()
class PHYSIS_API UPhysisSteamStatsLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/**
	 * Unlocks a Steam achievement by its API name (the name typed into Steamworks).
	 * 0: Steam is not there (the editor, a copy started without Steam) or does not know the name;
	 * 1: unlocked now; 2: the player had it already.
	 */
	UFUNCTION(BlueprintCallable, Category = "Physis|Steam")
	static int32 UnlockAchievement(const FString& ApiName);
};
