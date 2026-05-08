# Generated support files

This folder contains three files requested by the project:

1. `roman.txt.pk`
   - Pickle dictionary mapping integer sonnet numbers to Roman numerals.
   - Used by `indexer.PIndex.get_poem()`.

2. `chat_client_class.py`
   - Command-line client class required by `chat_cmdl_client.py`.
   - Keeps the terminal client runnable alongside the GUI client.

3. `mnist_cnn_model.pth`
   - Generated untrained architecture-compatible checkpoint.
   - Important: for a real demo, replace this with a trained checkpoint by running `CNN.py` in an environment where MNIST can be downloaded.

Recommended final command to train a real model:

```bash
python CNN.py
```

After training, keep the produced `mnist_cnn_model.pth` in the same folder as `CNN.py`, or update `load_model()` to read from a `models/` directory.
