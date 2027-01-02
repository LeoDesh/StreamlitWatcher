### Changes

### 0.6.7
- fixing error with empty dataframes (new year)
- stop displaying full error msg
- comparison displays latest year, only when there are sufficient runs
- fixing showing "rerun" in prod
- color assignment for activities

### 0.6.6

- upgrade to streamlit 1.69
- activity fix and general handling of unknown activities
- dialog view adaption
- metrics within dialog dependant on activity
- added time pills to more dashboards
- fixed issue with floating values for heart rate per minute

### 0.6.5

- fix activity 'nan' (tennis_v2, lap_swimming)
- layout adjustment
- reducing redis job frequency
- segmented control spacing issue fixed
- metric borders 

### 0.6.4

- added fix for new activity types
- updating old activities
- fixed test issues
- individual metrics per activity

### 0.6.3

- added page tracking to every page
- fixed issue with steps update
- added segmented control for steps, distance and activities
- steps & distance have a non cumulated chart
- activities has a histogram grouped by activity types
- CI Pipeline change

### 0.6.2

- fix activity update
- adjusting extension function (added test)

#### 0.6.1

- month to day restriction in comparisons (metrics in steps and distance)
- redis cronjob schedule & logger adaption
- added monthly pace chart
- prettified values for dialog
- pace charts legends adapted

#### 0.6.0

- using redis to refresh data
- removed files from data
- updated README.md and .env.example

#### 0.5.3

- workflow update
- added anonymous logging
- decorated corresponding functions

#### 0.5.2

- added sort item and order for dialog boxes
- removed duplicate st.set_page_layout

#### 0.5.1

- refactored dialog, reset after exiting the dialog
- added dialog for pace and distance range histogram
- adjusted paths in url, created separate function
- added ytd toggle for overview pages
- added *step bar chart* to show more details

#### 0.5.0

- pagination for activities
- dialog section for distance & step bar chart

#### 0.4.0

- switch to Docker Compose
- added nginx for deployment

#### 0.3.6

- tests documentation for parametrization
- format option for heatmap
- removed archive and storage of downloaded activity files
- moved pytest.ini into pyproject.toml

#### 0.3.5

- heatmap color scale change
- path utils tests implemented
- consistent naming of variables
- refactoring
- additional tests

#### 0.3.4

- refactored navigation. path utilities moved to **utils package**
- split streamlit_helpers.utils module into *components*,*model*,*navigation*
- docstrings for navigation utilities with examples
- renaming functions to better reflect their purpose
- renamed tests to match app folders
- extending test suite

#### 0.3.3
- refactoring utils
- breaking models apart
- test suite expansion

#### 0.3.2
- project migration, views & streamlit_utils moved into garmin folder
- reformatted sidebar to also highlight activities
- renaming packages
- renaming modules

#### 0.3.1
- updated streamlit version to 1.63
- fixed bug with page links
- restructured dependencies in navigation
- added CHANGELOG.md
- adapted tests for new streamlit version

#### 0.3.0
- Starting changelog.
- Sections with individual pages
- branding with logo
- icons for sections
