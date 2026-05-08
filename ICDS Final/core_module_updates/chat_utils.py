import socket
import time

import os
import socket
import time

ENCODING = "utf-8"
HEADER_SIZE = 8  # 8 位足够应付后续文件/图片/长回复扩展

CHAT_IP = os.getenv("CHAT_HOST", "127.0.0.1")
CHAT_PORT = int(os.getenv("CHAT_PORT", "1112"))
SERVER = (CHAT_IP, CHAT_PORT)

menu = "\n++++ Choose one of the following commands\n \
        time: calendar time in the system\n \
        who: to find out who else are there\n \
        c _peer_: to connect to the _peer_ and chat\n \
        ? _term_: to search your chat logs where _term_ appears\n \
        p _#_: to get number <#> sonnet\n \
        q: to leave the chat system\n\n"

S_OFFLINE   = 0
S_CONNECTED = 1
S_LOGGEDIN  = 2
S_CHATTING  = 3

SIZE_SPEC = 5

CHAT_WAIT = 0.2

def print_state(state):
    print('**** State *****::::: ')
    if state == S_OFFLINE:
        print('Offline')
    elif state == S_CONNECTED:
        print('Connected')
    elif state == S_LOGGEDIN:
        print('Logged in')
    elif state == S_CHATTING:
        print('Chatting')
    else:
        print('Error: wrong state')

# chat_utils.py
# 建议替换第 7-10 行 + 第 42-73 行

import os
import socket
import time

ENCODING = "utf-8"
HEADER_SIZE = 8  # 8 位足够应付后续文件/图片/长回复扩展

CHAT_IP = os.getenv("CHAT_HOST", "127.0.0.1")
CHAT_PORT = int(os.getenv("CHAT_PORT", "1112"))
SERVER = (CHAT_IP, CHAT_PORT)

def recv_exact(sock: socket.socket, nbytes: int) -> bytes:
    
    buffer = bytearray()
    while len(buffer) < nbytes:
        chunk = sock.recv(nbytes - len(buffer))
        if not chunk:
            raise ConnectionError("Peer disconnected while receiving data")
        buffer.extend(chunk)
    return bytes(buffer)

def mysend(sock: socket.socket, msg: str) -> None:
    """
    发送一个长度前缀帧。
    帧格式：8 字节 ASCII 长度头 + UTF-8 编码正文
    """
    body = msg.encode(ENCODING)
    header = f"{len(body):0{HEADER_SIZE}d}".encode("ascii")
    sock.sendall(header + body)

def myrecv(sock: socket.socket) -> str:
    """
    接收一个完整长度前缀帧，并返回解码后的字符串。
    """
    header = recv_exact(sock, HEADER_SIZE)
    size = int(header.decode("ascii"))
    body = recv_exact(sock, size)
    return body.decode(ENCODING)

def text_proc(text, user):
    ctime = time.strftime('%d.%m.%y,%H:%M', time.localtime())
    return('(' + ctime + ') ' + user + ' : ' + text) # message goes directly to screen
