#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Command-line client wrapper for the socket chat system.

This file is required by chat_cmdl_client.py:

    from chat_client_class import *
    client = Client(args)
    client.run_chat()

The GUI client is the main recommended interface for the final project, but this
class keeps the original terminal client runnable. It is useful for testing the
server quickly without opening Tkinter windows.
"""

import json
import socket
import select
import sys
from typing import Optional

from chat_utils import SERVER, mysend, myrecv, menu, S_LOGGEDIN, S_OFFLINE
from client_state_machine import ClientSM


class Client:
    """A simple command-line chat client.

    Responsibilities:
    - connect to the server;
    - ask the user for login information;
    - pass user commands to ClientSM;
    - receive server packets and pass them back to ClientSM;
    - print user-facing output in the terminal.

    The design intentionally keeps all socket messages in the same length-prefixed
    protocol defined by chat_utils.py, so the command-line client and GUI client
    can talk to the same server.
    """

    def __init__(self, args=None):
        self.args = args
        self.server_address = SERVER
        if args is not None and getattr(args, "d", None):
            self.server_address = (args.d, SERVER[1])

        self.socket: Optional[socket.socket] = None
        self.sm: Optional[ClientSM] = None

    def connect(self) -> None:
        """Open a TCP connection to the chat server."""
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect(self.server_address)
        self.sm = ClientSM(self.socket)

    def login(self) -> bool:
        """Prompt for username/password and perform server login."""
        assert self.socket is not None
        assert self.sm is not None

        name = input("Username: ").strip()
        password = input("Password: ").strip()
        mysend(self.socket, json.dumps({
            "action": "login",
            "name": name,
            "password": password,
        }))

        response = json.loads(myrecv(self.socket))
        status = response.get("status")

        if status == "ok":
            self.sm.set_state(S_LOGGEDIN)
            self.sm.set_myname(name)
            print(f"Logged in as {name}.")
            print(menu)
            return True

        if status == "wrong-password":
            print("Login failed: wrong username or password.")
        elif status == "duplicate":
            print("Login failed: this user is already logged in.")
        else:
            print(f"Login failed: {response}")
        return False

    def run_chat(self) -> None:
        """Main terminal event loop.

        The loop listens to both stdin and the socket. This preserves the original
        assignment style while still using the upgraded JSON protocol.
        """
        self.connect()
        if not self.login():
            self.close()
            return

        assert self.socket is not None
        assert self.sm is not None

        while self.sm.get_state() != S_OFFLINE:
            try:
                readable, _, _ = select.select([sys.stdin, self.socket], [], [])

                user_msg = ""
                peer_msg = ""

                if sys.stdin in readable:
                    user_msg = sys.stdin.readline().strip()

                if self.socket in readable:
                    peer_msg = myrecv(self.socket)

                output = self.sm.proc(user_msg, peer_msg)
                if output:
                    print(output)

            except (KeyboardInterrupt, EOFError):
                print("\nExiting client.")
                break
            except Exception as exc:
                print(f"Client error: {exc}")
                break

        self.close()

    def close(self) -> None:
        """Close the socket safely."""
        if self.socket is not None:
            try:
                self.socket.close()
            except OSError:
                pass
            self.socket = None
