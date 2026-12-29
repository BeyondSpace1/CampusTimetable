# CampusTimetable local query model 0.1

## Installation

Stop the server. Back up the existing application directory. Copy the contents of Application into the directory containing server.py. Replace matching files, keep campus.db and .venv, then reopen the usual launcher and refresh the browser. This bundle includes the earlier search patch. To revert, restore the application files from backup. The model runs with standard Python on the server. No extra pip packages, network access or GPU are needed for inference.

## Try Admin chat

- Shou lab 6
- When could I use lab 06?
- Which lab is the busiest?
- Which lab has the lowest utilisation?
- Who handles Robotics? (use a subject in your own timetable)

Room openings are candidates. Check the teacher and group separately. Rankings consider labs present in the schedule and use weekday utilisation, with shared activities and the daily cap. They cannot discover empty labs that are absent from the records. The schedule is weekly. Date-specific absence handling is outside this model.

## Scope and evaluation

A word-level recurrent language model trained from scratch predicts the next token, including a weighted query type after the prompt. A 32-dimensional embedding, 64-unit GRU and vocabulary projection have 36,082 parameters. Synthetic templates produced 4,576 unique sequences with placeholders. No institution records, conversations, uploads or credentials entered training. The software maps recognised entities to placeholders and uses live rows to compute responses. This model has no write interface. The existing explicit commands, optional AI translator and planner approval flow are separate. No incremental learning occurs during use.

Development accuracy improved from 26/35 to 33/35 after revising training examples. On 35 separate synthetic prompts, 28 predictions matched the expected type before confidence filtering and rule checks. These small tests use placeholders and measure intent prediction only. Errors include schedule versus availability, unsupported questions and ranking direction. A low score falls back to the prior parser. Unsupported phrasing can still be misread. Check the returned room and period. Use explicit codes for changes.

## Reproduce

In a separate training directory with Python 3.12 and Torch 2.16.0 CPU, run python train_micro.py. This creates timetable_lm.json and evaluation.json. Run python benchmark.py for the separate test. Keep the training directory separate from the application. Copy the trained JSON to the same directory as timetable_nlp.py to test new weights. Run python -m unittest discover in the installed application environment. Training results may vary across environments.
