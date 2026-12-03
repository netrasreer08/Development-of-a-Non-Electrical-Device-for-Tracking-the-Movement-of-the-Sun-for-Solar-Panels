# SolarTrack – Sun Tracking Simulation

☀️ An interactive solar panel sun-tracking simulation built using Python, Streamlit, Pandas, NumPy and Matplotlib.

🚀 **Live Demo:** https://mynewapp-1.streamlit.app

Explore solar tracking simulations, efficiency comparisons, energy generation estimates and environmental impact analysis.
# SolarTrack - Sun Tracking Simulation

A Streamlit-based solar panel sun-tracking simulation dashboard using Python, Pandas, Matplotlib and NumPy.

## Start by double-clicking (Windows)

1. Extract the complete ZIP file to a folder on your computer.
2. If Python 3 is not installed, install it once from https://www.python.org/downloads/ and select **Add Python to PATH** during setup.
3. Double-click **Open_SolarTrack.bat**. A setup window will show progress and open the browser when the dashboard is ready.
4. On first launch, the launcher silently installs the required Python packages. An internet connection is needed for this one-time setup.
5. The launcher starts the dashboard in the background and opens it at http://localhost:8501 in your default browser. Allow a few seconds for the first page to load. You do not need to open VS Code or type commands.

For later launches, simply double-click **Open_SolarTrack.bat** again. Keep the minimized server window open while using the dashboard.

## Files

- `Open_SolarTrack.bat` - Windows double-click launcher with visible setup/error messages.
- `app.py` - Streamlit dashboard.
- `solar_tracking.py` - standalone simulation calculations.
- `solar_data.csv` - sample solar-angle dataset.
- `assets/solar_hero.png` - dashboard hero image.
- `requirements.txt` - Python dependencies.


## Additional SolarTrack Plus features

- Advanced what-if simulator for tilt, direction, shading, dust, temperature and system losses.
- Battery backup capacity planner (Wh and Ah estimates).
- System cost, annual savings and simple payback estimator.
- Interactive maintenance checklist.
- Downloadable project summary and processed dataset.

All advanced outputs are simplified educational estimates, not engineering specifications.


## Additional SolarTrack Pro tools
- Scenario Lab for comparing sample operating conditions
- 12-month illustrative energy and value projection
- Household appliance energy-use matching calculator
- Editable environmental impact assumptions
- Save and export simulation runs during the current app session

## Launch
On Windows, double-click `Open_SolarTrack.bat`. It installs missing Python packages on first run, starts the local Streamlit server, and opens the dashboard in the default browser. Keep the server window open while using the dashboard. Python 3 is required.
