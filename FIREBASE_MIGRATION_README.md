# REXXGLORY Firebase Realtime Database migration

## Storage behavior
The original application and account-generation flow are the baseline. Persistent application records are stored in Firebase Realtime Database; the app does not write its application data to local JSON files. Static templates and transient in-memory runtime state remain local/by design.

Set `FIREBASE_DATABASE_URL` to the Realtime Database URL belonging to the REXXGLORY Firebase project. No Firebase project URL or credentials are hardcoded in source.

## Required server credential (cannot be replaced by the web API key)
The supplied Firebase `apiKey` is a public client configuration value. It does not authorize a trusted Python server to write protected database data.

This project uses the Firebase Admin SDK. Create a service-account private key in Firebase Console > Project settings > Service accounts > Generate new private key. Keep it private.

Configure the deployment with all of:
- `FIREBASE_DATABASE_URL`: the exact Realtime Database URL for the REXXGLORY Firebase project.
- `FIREBASE_SERVICE_ACCOUNT_JSON`: the complete service-account JSON as a single-line JSON value; or
- `GOOGLE_APPLICATION_CREDENTIALS`: path to a securely mounted service-account JSON file.

Never commit the service-account JSON into the ZIP or source repository. The Admin SDK bypasses Realtime Database security rules, so protect this credential and keep authorization checks in the Python application.

## Firebase database rules
Do not make the database publicly readable or writable. The Python Admin SDK authenticates with the service account. Set database rules to deny unauthenticated client access, and expose data only through the existing authenticated server routes.

## Deployment
1. Deploy this ZIP using the existing deployment configuration.
2. Add the service-account credential variable securely to Render and Railway.
3. Redeploy.
4. Check startup logs for Firebase credential or permission errors.
5. If you have legacy JSON files on an existing persistent disk/container, place/run `migrate_local_json_to_firebase.py` in that same application directory while those files are still available. The importer merges only missing records and never deletes the old files.
6. Confirm the records in Firebase Console > Realtime Database.

## Database paths
- `/users` (username keys are URL-safe base64 encoded)
- `/accounts/by_uid/{uid}`
- `/devices/{uid}`
- `/token_cache/{uid}`
- `/glory`
- `/clan_history`
- `/clan_state/joined_uids`
- `/teams/{group_id}`
- `/coupons`
- `/notices`
- `/generated_accounts/by_uid/{uid}`
- `/generated_accounts/{category}/{uid}`
- `/proxy_cache/working/{sha256}`

## Important limitations / validation
- No legacy runtime JSON data files were included in the supplied ZIP. The ZIP contained source code only, so existing live Render/Railway data cannot be imported from this ZIP. Use the included importer against the old files while they are still accessible.
- Firebase Admin SDK credentials were not supplied, and no live database connection/write/read/restart test could be performed here.
- The browser's installation identifier and dismissed-notice list in `templates/login.html` and `templates/dashboard.html` remain in browser `localStorage`. They are client-local identity/UI state and were not converted in this migration. This is a known remaining local persistence item.
- Generated account JSON records and proxy cache are stored in Firebase. The former plaintext `.txt` export files are no longer written; do not rely on local text exports.
- Static HTML templates/assets and transient in-memory runtime state remain local/by design.
