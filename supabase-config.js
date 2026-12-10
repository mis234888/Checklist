// Public Supabase browser configuration. The publishable/anon key is intended for client use;
// protect every table with RLS. Never place a service_role/secret key in this file.
window.DAYMARK_SUPABASE = {
  url: 'https://ntxamtuzbujmkisacyhu.supabase.co',
  anonKey: 'sb_publishable_FxZMMOIY8WbeOWjleW10dw_R272XNwz',
  // Edge Function for inviting/creating users (deployed separately).
  // Replace with your actual function URL after deploying supabase/functions/invite-user.
  inviteUserUrl: 'https://ntxamtuzbujmkisacyhu.supabase.co/functions/v1/invite-user'
};
