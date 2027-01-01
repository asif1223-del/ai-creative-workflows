# AI Creative Workflows

A small, open-source starter project for planning timestamped visual scenes from narration scripts.

## What it does

The included `scene_timeline.py` utility reads a simple timestamped script and checks:
- whether scene timestamps are in chronological order;
- whether there are gaps or overlaps between scenes;
- whether scene durations fall within a configurable range (default: 4–8 seconds).

It does **not** generate images or call an AI service. It is a local planning and quality-checking tool.

## Requirements

- Python 3.9 or newer
- No third-party packages required

## Quick start

```bash
python scene_timeline.py examples/sample_timeline.txt
```

Use custom duration limits:

```bash
python scene_timeline.py examples/sample_timeline.txt --min-duration 3 --max-duration 8
```

## Input format

Put one scene per line, using `MM:SS | scene description`:

```text
00:00 | Opening scene: introduce the topic.
00:06 | Show the main idea with a simple visual metaphor.
00:13 | Move to the next example.
```

The tool treats each timestamp as a scene start. The next timestamp determines the previous scene's duration. The final scene needs an explicit end time, supplied with `--end-time MM:SS`.

```bash
python scene_timeline.py examples/sample_timeline.txt --end-time 00:20
```

## Project structure

```text
ai-creative-workflows/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CHANGELOG.md
├── scene_timeline.py
├── examples/
│   └── sample_timeline.txt
└── tests/
    └── test_scene_timeline.py
```

## Development

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Contributing

Bug reports, documentation improvements, and tested feature suggestions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
