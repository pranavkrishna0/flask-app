# Art Festival Scoreboard & Schedule (Flask)

A Flask website for tracking group standings and event schedules for an art festival featuring 5 groups and 40 events.

## Features

- **Group Standings** - View rankings of 5 art groups based on points from completed events
- **Event Schedule** - Browse all 40 events across 5 days with dates, times, groups, event types, and venues
- **Modern UI** - Clean, dark-themed interface with responsive design

## Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app:

   ```bash
   python app.py
   ```

4. Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Pages

- **/** — Home: Group standings preview and upcoming events
- **/scoreboard** — Full group standings with points and rankings
- **/schedule** — Complete schedule of all 40 events

## Data Structure

The app includes sample data for:
- **5 Groups**: Luminous Collective, Echo Chamber, Canvas Dreams, Rhythm & Hue, Abstract Visions
- **40 Events**: Distributed across 5 days with various event types (Live Performance, Art Exhibition, Interactive Workshop, Music Concert, Dance Showcase, Poetry Reading, Film Screening, Theater Play, Digital Art Display, Sculpture Garden, Photography Gallery, Street Art)

Edit the `SCOREBOARD` and `SCHEDULE` data in `app.py` to customize for your festival.
