# Webb Robotics 2027 build season planner

A static site (GitHub Pages) backed by Firebase Firestore. Anyone with the link can view the plan. Leaders sign in with Google to edit; the admin manages the editor list on the People page. The admin is set only in the Firestore rules in the Firebase console, so no email address is stored in this repo.

- `index.html`: the whole app.
- `config.js`: Firebase web config.
- `firestore.rules`: template for the rules in the Firebase console (replace ADMIN_EMAIL there, not here).
- `seed.json`: the starting tasks and calendar from the 2027 Google Sheet (no people; they add themselves). The admin loads it once with the button shown when the database is empty.
