"""Reusable input montages for common competitive Melee techniques."""

from melee.bot.techskill.attack import AttackMontage
from melee.bot.techskill.chargeable_special import (
    FlareBladeMontage,
    JigglypuffRolloutMontage,
    LuigiGreenMissileMontage,
    ShieldBreakerMontage,
    SkullBashMontage,
)
from melee.bot.techskill.common import WavedashDirection
from melee.bot.techskill.double_jump_cancel import DoubleJumpCancelMontage
from melee.bot.techskill.initiate_dash import InitiateDashMontage
from melee.bot.techskill.ledgedash import LedgedashMontage
from melee.bot.techskill.link_bow import LinkBowMontage
from melee.bot.techskill.link_forward_smash import LinkForwardSmashMontage
from melee.bot.techskill.multishine import MultishineMontage
from melee.bot.techskill.perfect_pivot import PerfectPivotMontage
from melee.bot.techskill.platform_drop import PlatformDropFastFallMontage
from melee.bot.techskill.quick_attack import QuickAttackDirection, QuickAttackMontage
from melee.bot.techskill.sdi import SDIMontage
from melee.bot.techskill.smash_attack import SmashAttackMontage
from melee.bot.techskill.smash_turn_jump import SmashTurnJumpMontage
from melee.bot.techskill.storable_chargeable_special import (
    ChargeStoreInput,
    DonkeyKongGiantPunchMontage,
    MewtwoShadowBallMontage,
    SamusChargeShotMontage,
    SheikNeedleStormMontage,
)
from melee.bot.techskill.super_wavedash import SWDType, SuperWavedashMontage
from melee.bot.techskill.sword_dance import SwordDanceMontage
from melee.bot.techskill.wavedash import WavedashMontage
from melee.bot.techskill.yoshi_egg_throw import YoshiEggThrowMontage

__all__ = [
    "AttackMontage",
    "ChargeStoreInput",
    "DonkeyKongGiantPunchMontage",
    "DoubleJumpCancelMontage",
    "FlareBladeMontage",
    "InitiateDashMontage",
    "JigglypuffRolloutMontage",
    "LedgedashMontage",
    "LinkBowMontage",
    "LinkForwardSmashMontage",
    "LuigiGreenMissileMontage",
    "MewtwoShadowBallMontage",
    "MultishineMontage",
    "PerfectPivotMontage",
    "PlatformDropFastFallMontage",
    "QuickAttackDirection",
    "QuickAttackMontage",
    "SDIMontage",
    "SamusChargeShotMontage",
    "SheikNeedleStormMontage",
    "ShieldBreakerMontage",
    "SkullBashMontage",
    "SmashAttackMontage",
    "SmashTurnJumpMontage",
    "SuperWavedashMontage",
    "SWDType",
    "SwordDanceMontage",
    "WavedashDirection",
    "WavedashMontage",
    "YoshiEggThrowMontage",
]
