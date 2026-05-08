# Core Module Update Report

This report explains how the updated `chat_group.py`, `client_state_machine.py`, `chat_utils.py`, `indexer.py`, and `AllSonnets.txt` improve the final chat project.

## 1. `chat_utils.py`

### Problem in the old version
The original file contained duplicated imports and mixed protocol constants. It also used a short length header in one section and a different larger header in another section.

### Modification
The new file defines one clear socket protocol:

```text
8-byte ASCII length header + UTF-8 payload
```

It also supports environment variables:

```bash
CHAT_HOST=127.0.0.1
CHAT_PORT=1112
```

### Project improvement
This makes the project more stable when sending longer chatbot replies or base64 image data. It also makes the demo easier because the host and port can be changed without editing source code.

## 2. `chat_group.py`

### Problem in the old version
The original group logic used raw lists and did not prevent duplicate room membership clearly. The displayed `/who` output was also hard to read.

### Modification
The new file keeps the original public API but adds clearer room management and readable output. It supports:

- idle users;
- active chat rooms;
- joining an existing peer's room;
- safely leaving and closing one-person rooms.

### Project improvement
This makes the group-chat behavior more convincing and prepares the project for high-score features such as group chatbot interaction or multiplayer mini-games.

## 3. `indexer.py`

### Problem in the old version
The original search was case-sensitive and punctuation-sensitive. Searching `love` would not necessarily match `Love,` or `LOVE`.

### Modification
The new version tokenizes text using a regular expression and converts words to lowercase. It also uses safer file loading and clearer error messages.

### Project improvement
The search feature becomes much more useful in the GUI demo. It improves both chat-history search and sonnet search.

## 4. `client_state_machine.py`

### Problem in the old version
The original state machine mixed several message formats and could accidentally append disconnect text even after a normal exchange message. It also did not display the user's own sent message clearly.

### Modification
The new version separates the logic into helper methods:

- logged-in commands;
- incoming packets while idle;
- outgoing chat messages;
- incoming packets while chatting.

### Project improvement
The client becomes easier to debug and easier to explain in the final presentation. It also better satisfies the GUI requirement that both sent and received messages should be displayed.

## 5. `AllSonnets.txt`

### Problem in the old version
The data file was usable, but line endings and trailing spaces could create inconsistent indexing results across systems.

### Modification
The new file normalizes line endings and removes trailing spaces while preserving poem content.

### Project improvement
The poem feature becomes more stable across Windows, macOS, Linux, and GitHub submissions.

## Suggested final project structure

```text
project/
├── chat_server_chatbot_fixed.py
├── GUI_chatbot_fixed.py
├── chat_cmdl_client.py
├── chat_client_class.py
├── chat_utils.py
├── client_state_machine.py
├── chat_group.py
├── indexer.py
├── CNN.py
├── AllSonnets.txt
├── roman.txt.pk
├── mnist_cnn_model.pth
└── docs/
    └── CORE_MODULES_UPDATE_REPORT.md
```

## How these changes help the score

The guideline requires a stable GUI, real-time message updates, clear formatting, and integration of selective features. These modules improve the underlying reliability of those features. In particular:

- `chat_utils.py` improves network reliability.
- `chat_group.py` improves group-chat behavior.
- `indexer.py` improves search and poem retrieval.
- `client_state_machine.py` improves command handling and GUI output.
- `AllSonnets.txt` improves cross-platform data stability.
