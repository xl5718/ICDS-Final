"""
client_state_machine.py
=======================
Client-side command interpreter for the chat system.

This module is used by both the command-line client and the GUI client. It takes
local user input plus optional peer/server messages, sends the correct JSON
request to the server, updates the client state, and returns text for display.
"""

from __future__ import annotations

import json
from typing import Any, Dict

from chat_utils import *


class ClientSM:
    """Finite-state machine for one chat client."""

    def __init__(self, s):
        self.state = S_OFFLINE
        self.peer = ""
        self.me = ""
        self.out_msg = ""
        self.s = s

    def set_state(self, state: int) -> None:
        self.state = state

    def get_state(self) -> int:
        return self.state

    def set_myname(self, name: str) -> None:
        self.me = name

    def get_myname(self) -> str:
        return self.me

    def _send_json(self, packet: Dict[str, Any]) -> None:
        """Serialize and send one JSON packet."""
        mysend(self.s, json.dumps(packet))

    def _recv_json(self) -> Dict[str, Any]:
        """Receive one JSON packet from the server."""
        raw = myrecv(self.s)
        return json.loads(raw)

    def connect_to(self, peer: str) -> bool:
        """Ask the server to connect this client to ``peer``."""
        self._send_json({"action": "connect", "target": peer})
        response = self._recv_json()
        status = response.get("status")

        if status == "success":
            self.peer = peer
            self.out_msg += f"You are connected with {self.peer}\n"
            return True
        if status == "busy":
            self.out_msg += "User is busy. Please try again later\n"
        elif status == "self":
            self.out_msg += "Cannot talk to yourself.\n"
        else:
            self.out_msg += "User is not online. Try again later.\n"
        return False

    def disconnect(self) -> None:
        """Leave the current chat room but stay logged in."""
        self._send_json({"action": "disconnect"})
        if self.peer:
            self.out_msg += f"You are disconnected from {self.peer}\n"
        self.peer = ""

    def _handle_loggedin_command(self, my_msg: str) -> None:
        """Handle commands available after login but before active chatting."""
        if my_msg == "q":
            self.out_msg += "See you next time!\n"
            self.state = S_OFFLINE
            return

        if my_msg == "time":
            self._send_json({"action": "time"})
            self.out_msg += "Time is: " + self._recv_json().get("results", "")
            return

        if my_msg == "who":
            self._send_json({"action": "list"})
            self.out_msg += "Here are all the users in the system:\n"
            self.out_msg += self._recv_json().get("results", "")
            return

        if my_msg.startswith("c ") or (my_msg.startswith("c") and len(my_msg) > 1):
            peer = my_msg[1:].strip()
            if peer and self.connect_to(peer):
                self.state = S_CHATTING
                self.out_msg += f"Connect to {peer}. Chat away!\n\n"
                self.out_msg += "-----------------------------------\n"
            else:
                self.out_msg += "Connection unsuccessful\n"
            return

        if my_msg.startswith("?"):
            term = my_msg[1:].strip()
            self._send_json({"action": "search", "target": term})
            search_rslt = self._recv_json().get("results", "").strip()
            self.out_msg += (search_rslt + "\n\n") if search_rslt else f"'{term}' not found\n\n"
            return

        if my_msg.startswith("p") and my_msg[1:].strip().isdigit():
            poem_idx = my_msg[1:].strip()
            self._send_json({"action": "poem", "target": poem_idx})
            poem = self._recv_json().get("results", "")
            self.out_msg += (poem + "\n\n") if poem else f"Sonnet {poem_idx} not found\n\n"
            return

        self.out_msg += menu

    def _handle_server_packet_loggedin(self, packet: Dict[str, Any]) -> None:
        """Handle incoming packets while idle/logged in."""
        if packet.get("action") == "connect":
            self.peer = packet.get("from", "")
            self.out_msg += f"Request from {self.peer}\n"
            self.out_msg += f"You are connected with {self.peer}. Chat away!\n\n"
            self.out_msg += "-----------------------------------\n"
            self.state = S_CHATTING
        elif packet.get("action") == "chatbot_reply":
            self.out_msg += "[Bot] " + packet.get("message", "") + "\n"
        elif packet.get("action") == "digit_result":
            self.out_msg += packet.get("message", "") + "\n"
        elif packet.get("action") == "system":
            self.out_msg += packet.get("message", "") + "\n"

    def _handle_chatting_input(self, my_msg: str) -> None:
        """Send a chat message to the current peer/group."""
        self._send_json({
            "action": "exchange",
            "from": f"[{self.me}]",
            "message": my_msg,
        })
        self.out_msg += f"[{self.me}] {my_msg}\n"

        if my_msg == "bye":
            self.disconnect()
            self.state = S_LOGGEDIN
            self.peer = ""

    def _handle_chatting_packet(self, packet: Dict[str, Any]) -> None:
        """Handle incoming packets while actively chatting."""
        action = packet.get("action")

        if action == "exchange":
            sender = packet.get("from", "")
            message = packet.get("message", "")
            self.out_msg += f"{sender} {message}\n"
            return

        if action == "disconnect":
            leaver = packet.get("from", self.peer or "Your peer")
            self.out_msg += packet.get("msg", f"{leaver} left the chat\n")
            self.peer = ""
            self.state = S_LOGGEDIN
            self.out_msg += menu
            return

        if action == "chatbot_reply":
            self.out_msg += "[Bot] " + packet.get("message", "") + "\n"
            return

        if action == "digit_result":
            self.out_msg += packet.get("message", "") + "\n"
            return

        if action == "system":
            self.out_msg += packet.get("message", "") + "\n"

    def proc(self, my_msg: str, peer_msg: str) -> str:
        """Process local input and/or one incoming server message.

        Args:
            my_msg: Text typed by the user. Empty string means no local input.
            peer_msg: Raw JSON string received from the server. Empty string
                means no incoming message.

        Returns:
            Text that should be appended to the terminal/GUI message window.
        """
        self.out_msg = ""

        packet: Dict[str, Any] | None = None
        if peer_msg:
            try:
                packet = json.loads(peer_msg) if isinstance(peer_msg, str) else peer_msg
            except json.JSONDecodeError as err:
                return f"json.loads failed: {err}\n"

        if self.state == S_LOGGEDIN:
            if my_msg:
                self._handle_loggedin_command(my_msg.strip())
            if packet:
                self._handle_server_packet_loggedin(packet)

        elif self.state == S_CHATTING:
            if my_msg:
                self._handle_chatting_input(my_msg)
            if packet:
                self._handle_chatting_packet(packet)

        elif self.state == S_OFFLINE:
            if my_msg:
                self.out_msg += "You are offline. Please log in first.\n"

        else:
            self.out_msg += "Invalid client state.\n"
            print_state(self.state)

        return self.out_msg
