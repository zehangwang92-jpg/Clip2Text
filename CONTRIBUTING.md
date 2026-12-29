# Contributing

Keep the tool local and focused on text extraction. Use synthetic examples.
Never commit recordings, credentials, model weights or personal notes.

Run these checks from the repository root before opening a pull request.

```sh
python3 -m unittest discover -s tests -v
swiftc -typecheck clip2text/ocr.swift
zsh -n Clip2Text.command
```

The unit tests use mock speech and OCR results. For media changes, also test
a short recording on Apple silicon and include your macOS version, commands,
expected behavior and observed output. Check paths with spaces and repeat
the import after editing the first note.
