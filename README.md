# JARVIS: a personal voice assistant

> **Under active development.** This project is in its early stages. Most of what's described below is planned and not built yet.

## What is it?

JARVIS is a voice assistant I'm building from scratch. You say **"Hey JARVIS"** and ask a question out loud. JARVIS answers by voice, using:

- **My own documents**, such as notes, lecture slides and project plans
- **The web**, for anything current, like news or the weather
- **General knowledge**, for everyday questions

When an answer comes from a document or a website, JARVIS says where it came from. If it can't find something, it says so instead of guessing.

## Why I'm building it

1. **To learn.** I'm building every part myself so I understand how it all works, rather than plugging together ready-made tools.
2. **To use it.** I want a useful assistant for my own notes and quick questions.
3. **To show my work.** The finished project will include tests, measured results and a demo.

## How it will work (in short)

- A small **listener** program waits for the wake word. It's light enough to run on a Raspberry Pi, and nothing is sent anywhere until you say "Hey JARVIS".
- The main **brain** runs on my PC. It turns your speech into text, decides where to look for the answer, finds the relevant information and speaks the reply.
- **Privacy:** recordings of your voice aren't kept, and there's a fully offline mode that doesn't need any paid services.

## Roadmap

| Stage | Goal | Status |
|---|---|---|
| 1 | Set up the project and build a quick voice prototype | 🔄 In progress |
| 2 | Answer typed questions about my documents, with sources | ⏳ Planned |
| 3 | Make the answers more accurate and measure how good they are | ⏳ Planned |
| 4 | Handle follow-up questions and search the web | ⏳ Planned |
| 5 | Talk to it out loud | ⏳ Planned |
| 6 | Make it hands-free with "Hey JARVIS" | ⏳ Planned |
| 7 | Prove the listener can run on a Raspberry Pi | ⏳ Planned |
| 8 | Release a demo anyone can try, with sample documents | ⏳ Planned |

## What I'm aiming for

- Replies that start within about **2–3 seconds** of you finishing speaking
- Answers that stick to what the sources actually say
- Saying **"I couldn't find that"** instead of making things up
- Rarely waking up by mistake
- Running costs of **a few pounds a month at most**, with a free offline option

## Later ideas

Interrupting JARVIS mid-answer, remembering preferences, controlling smart-home devices and calendars, and a more natural custom voice.

## Status

There's no setup guide yet because the project isn't ready to run. Instructions will be added as each stage is finished.
