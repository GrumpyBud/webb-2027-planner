# Webb Robotics 2027 build season planner

A static site (GitHub Pages) backed by Firebase Firestore. Anyone with the link can view the plan. Anyone can sign in with Google to add themselves to People. Leaders and mentors can edit the plan; the admin grants that with "Make leader" or "Add leader or mentor" on the People page. The admin is set only in the Firestore rules in the Firebase console, so no email address is stored in this repo.

This branch has the Timeline (Gantt), Tasks and People pages. The fuller version with Lab day, Calendar and Subteams pages is kept on the `full-version` branch.

- `index.html`: the whole app.
- `config.js`: Firebase web config.
- `firestore.rules`: template for the rules in the Firebase console (replace ADMIN_EMAIL there, not here).
- `seed.json`: the starting tasks and calendar from the 2027 Google Sheet (no people; they add themselves). The admin loads it once with the button shown when the database is empty.
