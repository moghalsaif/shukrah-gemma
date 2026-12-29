# shukrah-gemma

Shukrah-1: a LoRA fine-tune of Gemma 4 E4B that reads a person's own wearable data through tools before answering. Not a medical device. See [MODEL_CARD.md](MODEL_CARD.md).

![Architecture](docs/architecture.png)

## The app: Shukrah-1 report card

![Shukrah-1 report card](docs/screenshot.png)

[Watch the demo](docs/demo.mp4)

On a Mac, double-click `start.command`. Or by hand:

```sh
python app.py             # then open http://127.0.0.1:8707
```

## Workflow

![Workflow](docs/workflow.png)

## Results

| Test | Shukrah-1 | Base |
|---|---|---|
| ShukrahBench (/100) | 81 | 63 |
| Looks at data when needed | 95% | 42% |
| GSM8K | 38% | 91% |
| IFEval | 19% | 69% |

## Run it

Weights and training code are not in this repository yet.

## Limits

Draft model card. The model weights are not published.
