# HeartPlan

HeartPlan is an AI-inspired relationship clarity and growth coach that helps you date with intention. The CLI guides you through defining goals, journaling after experiences, and reflecting on emotional patterns to build healthier dating habits.

## Features
- **Dating Goal Setup:** capture up to three goals and motivations.
- **Post-Date Debrief:** conversational prompts for logging reflections.
- **Pattern Recognition:** lightweight tone analysis that spots recurring emotions and themes.
- **Coach Mode:** tone-aware micro-goals and affirmations to nudge progress.
- **Emotional Check-ins:** weekly summaries of emotional tone and energy.
- **Progress Dashboard:** quick clarity, energy, and resilience scores.
- **Privacy-First Journal:** all information is stored locally in a JSON file that you control.
- **Export:** save your insights to share with a therapist or archive.

## Getting Started
```bash
python -m heartplan.cli
```

The first launch walks you through choosing a tone preference (gentle, direct, or witty) and setting your first goals. Afterwards you can log reflections, review insights, refresh micro-goals, and export your data from the interactive menu.

### Command-line options
- `--data <path>` – store your HeartPlan data in a custom location.
- `--export <path>` – export the current insights to JSON and exit.
- `--show-dashboard` – print the progress dashboard without opening the interactive menu.

## Data Storage
HeartPlan stores data in `heartplan_data.json` by default. Set the `HEARTPLAN_STORAGE` environment variable or use the `--data` flag to change the location.

## License
This project is provided as part of a Codex Build prototype.
