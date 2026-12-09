// Public Supabase browser configuration. The publishable/anon key is intended for client use;
// protect every table with RLS. Never place a service_role/secret key in this file.
window.DAYMARK_SUPABASE = {
  url: 'https://rsldvjrizcsjnntcqkvw.supabase.co',
  anonKey: 'sb_publishable_zQXOoqNmvjcHjKkwYHKTyQ_rlz0_Y2L',
  // Edge Function for inviting/creating users (deployed separately).
  // Replace with your actual function URL after deploying supabase/functions/invite-user.
  inviteUserUrl: 'https://rsldvjrizcsjnntcqkvw.supabase.co/functions/v1/invite-user'
};
