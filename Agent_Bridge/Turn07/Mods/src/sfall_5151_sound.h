// Gameplay only. 5.1.5.1 ddraw.dll SHA-256:
// 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22
// Hook registration record file offset 0x197370: 60, hs_buildsfxweapon.
// #61 has no entry. Do not shift other IDs or affect an unrelated DLL.
#ifndef UWE_SFALL_5151_SOUND_H
#define UWE_SFALL_5151_SOUND_H
#include "headers/sfall/sfall.h"
#undef HOOK_BUILDSFXWEAPON
#define HOOK_BUILDSFXWEAPON (60)
#endif
