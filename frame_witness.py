"""Feed synthetic animation counters through the offline Console parser."""

import struct

import melee
from melee.slippstream import EventType
from melee.slpfilestreamer import SLPFileStreamer

SIZES = ((EventType.PRE_FRAME, 0x41), (EventType.POST_FRAME, 0x6D), (EventType.FRAME_BOOKEND, 5))


class CounterStream:
    def __init__(self) -> None:
        self.console = melee.Console(is_dolphin=False, path="synthetic.slp")
        stream = self.console._slippstream
        if not isinstance(stream, SLPFileStreamer):
            raise AssertionError("expected offline replay reader")
        self.contents = bytearray([EventType.PAYLOADS.value, 1 + 3 * len(SIZES)])
        for event, size in SIZES:
            self.contents.extend(struct.pack(">BH", event.value, size - 1))
        stream._contents = self.contents
        self.frame = 0

    def step(
        self,
        fighter: int,
        motion: int,
        raw: float,
        *,
        air: bool = False,
        hurt: int = 0,
        counter: int = 0,
        hitlag: int = 0,
        flags: int = 0,
    ) -> melee.PlayerState:
        self.frame += 1
        follower = fighter == melee.Character.NANA.value
        for event, size in SIZES:
            packet = bytearray(size)
            struct.pack_into(">Bi", packet, 0, event.value, self.frame)
            if event == EventType.POST_FRAME:
                if follower:
                    struct.pack_into(">BH", packet, 7, melee.Character.POPO.value, melee.Action.STANDING.value)
                    self.contents.extend(packet)
                struct.pack_into(">BBH", packet, 6, follower, fighter, motion)
                struct.pack_into(">f", packet, 0x22, raw)
                packet[0x26:0x2B] = flags.to_bytes(5, "big")
                struct.pack_into(">f", packet, 0x2B, counter)
                packet[0x2F] = int(air)
                packet[0x34] = hurt
                struct.pack_into(">f", packet, 0x49, hitlag)
            self.contents.extend(packet)
        state = self.console.step()
        if state is None or state.frame != self.frame:
            raise AssertionError(f"missing synthetic frame {self.frame}")
        leader = state.players[1]
        player = leader.nana if follower else leader
        if player is None or (player.character.value, player.action.value) != (fighter, motion):
            raise AssertionError(f"wrong fighter or motion on synthetic frame {self.frame}")
        return player
