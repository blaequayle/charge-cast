## Terra.do Software for Climate 
### Assignment 6: Final Project

### Objectives
- Complete a resume-worthy project at the intersection of software and climate solutions 
- Deepen your understanding of at least 1 of the deep dive topics

### Who did we build for?
The platform is aimed at vehicle fleet managers responsible for reducing the Scope 2 emissions of fleets of electric vehicles working within UK logistics companies. We chose to focus on the UK logistics company Hargreaves Services PLC which has three operational sites across the UK.

### What did we build?
A platform called ChargeCast which repurposes and visualises historical, current and forecasted carbon intensity data for generated electricity in the UK, provided by the UK’s National Energy System Operator’s (NESO) Carbon Intensity API. The carbon intensity of the grid electricity supplied to different sites can be visualised over a lookahead 48 hour period, including the grid mix. A series of three hour optimal charging windows are surfaced to the user, based on the DNO (Distribution Network Operator).

The UI is hosted using [Vercel](https://chargecast-frontend.vercel.app/) with Streamlit embedded into the pages which allowed us (a DS working in Python and an SE using Django & React ) to collaborate more smoothly in the limited time available. Note: Streamlit app will go into sleep mode if it has not been accessed recently.