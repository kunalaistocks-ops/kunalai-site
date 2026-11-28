/* One place the static site reads for the API.
   Both features stay off until the keys in api/.env exist.
   Turn a feature on here and set the matching flag in the API .env, then commit this file. */
window.KUNALAI = {
  apiBase: "https://api.kunalai.in",
  gateEnabled: false,
  requestsEnabled: false
};
