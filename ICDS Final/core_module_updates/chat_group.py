"""
chat_group.py
==============
Group/room manager for the distributed chat system.

This version keeps the public methods used by the original server
(`join`, `leave`, `connect`, `disconnect`, `list_all`, `list_me`) but improves
robustness and readability. It also prepares the project for higher-score
features such as group chatbot replies and multiplayer mini-games.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

S_ALONE = 0
S_TALKING = 1


@dataclass
class ChatRoom:
    """A simple chat room containing a list of members.

    The original project stored rooms as raw lists. A dataclass makes the room
    structure explicit and easier to extend later, for example by adding game
    scores, room titles, or chatbot history.
    """

    room_id: int
    members: List[str] = field(default_factory=list)

    def add(self, name: str) -> None:
        """Add a user only if they are not already in the room."""
        if name not in self.members:
            self.members.append(name)

    def remove(self, name: str) -> None:
        """Remove a user if present; ignore if already absent."""
        if name in self.members:
            self.members.remove(name)


class Group:
    """Track online users and chat-room membership.

    Design idea:
        - ``members`` maps username -> state.
        - ``chat_grps`` maps room_id -> list of usernames.

    The ``chat_grps`` public attribute is intentionally preserved for backward
    compatibility with the original server code, which may iterate over this
    dictionary directly.
    """

    def __init__(self) -> None:
        self.members: Dict[str, int] = {}
        self.chat_grps: Dict[int, List[str]] = {}
        self.grp_ever: int = 0

    def join(self, name: str) -> None:
        """Register a logged-in user as online and initially idle."""
        self.members[name] = S_ALONE

    def is_member(self, name: str) -> bool:
        """Return True if the user is currently logged in."""
        return name in self.members

    def leave(self, name: str) -> None:
        """Remove a user from the system and from any active room."""
        if name not in self.members:
            return
        self.disconnect(name)
        self.members.pop(name, None)

    def find_group(self, name: str) -> Tuple[bool, int]:
        """Find the room containing ``name``.

        Returns:
            ``(True, room_id)`` if found, otherwise ``(False, 0)``.
        """
        for room_id, members in self.chat_grps.items():
            if name in members:
                return True, room_id
        return False, 0

    def connect(self, me: str, peer: str) -> None:
        """Connect ``me`` to ``peer``.

        If ``peer`` is already in a room, ``me`` joins that room. Otherwise a new
        room is created. This supports both one-to-one chat and simple group chat
        behavior, which helps satisfy the project extension requirement.
        """
        if me not in self.members or peer not in self.members:
            return
        if me == peer:
            return

        # If I am already in a room, leave it first to avoid duplicate states.
        self.disconnect(me)

        peer_in_group, group_key = self.find_group(peer)
        if not peer_in_group:
            self.grp_ever += 1
            group_key = self.grp_ever
            self.chat_grps[group_key] = [peer]

        if me not in self.chat_grps[group_key]:
            self.chat_grps[group_key].append(me)

        for member in self.chat_grps[group_key]:
            self.members[member] = S_TALKING

    def disconnect(self, me: str) -> None:
        """Remove ``me`` from their current chat room, if any."""
        in_group, group_key = self.find_group(me)
        if not in_group:
            if me in self.members:
                self.members[me] = S_ALONE
            return

        self.chat_grps[group_key].remove(me)
        if me in self.members:
            self.members[me] = S_ALONE

        # If a room has one or zero members left, close it and mark remaining
        # members as idle. This avoids orphan one-person rooms.
        if len(self.chat_grps[group_key]) <= 1:
            for remaining in list(self.chat_grps[group_key]):
                if remaining in self.members:
                    self.members[remaining] = S_ALONE
            del self.chat_grps[group_key]

    def list_all(self) -> str:
        """Return a readable status report for the /who command."""
        idle = [name for name, state in self.members.items() if state == S_ALONE]
        talking = [name for name, state in self.members.items() if state == S_TALKING]

        lines = ["Users: ------------"]
        lines.append("Idle: " + (", ".join(sorted(idle)) if idle else "None"))
        lines.append("Talking: " + (", ".join(sorted(talking)) if talking else "None"))
        lines.append("Groups: -----------")
        if not self.chat_grps:
            lines.append("No active chat groups")
        else:
            for room_id, members in sorted(self.chat_grps.items()):
                lines.append(f"Room {room_id}: " + ", ".join(members))
        return "\n".join(lines) + "\n"

    def list_me(self, me: str) -> List[str]:
        """Return ``[me, peer1, peer2, ...]`` for the current room."""
        if me not in self.members:
            return []
        in_group, group_key = self.find_group(me)
        if not in_group:
            return [me]
        return [me] + [member for member in self.chat_grps[group_key] if member != me]


if __name__ == "__main__":
    g = Group()
    g.join("Alice")
    g.join("Bob")
    g.join("Cathy")
    g.connect("Alice", "Bob")
    g.connect("Cathy", "Bob")
    print(g.list_all())
    print(g.list_me("Alice"))
