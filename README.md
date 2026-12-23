# Install
1. Back up your database. On first start the app adds a `users` table and an `orders.user_id` column.
2. Copy into your project root: api.py, src/agent.py, src/database.py, and everything in static/
   (the HTML files, app.js and tailwind-config.js all sit directly in static/).
3. Start as before and hard-refresh the browser (Ctrl+Shift+R).

Existing orders are assigned to "Default user".
Stored in the database: users, conversations, messages, orders.
Stored in the browser: selected user, open conversation, unsent cart.
This is user selection, not login: anyone who can open the app can pick any user.
