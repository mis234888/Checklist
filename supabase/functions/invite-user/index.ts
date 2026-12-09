import { serve } from 'https://deno.land/std@0.168.0/http/server.ts'
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2'

const corsHeaders = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type',
}

const supabaseUrl = Deno.env.get('SUPABASE_URL')!
const supabaseServiceKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!

serve(async (req) => {
  // Handle CORS preflight
  if (req.method === 'OPTIONS') {
    return new Response('ok', { headers: corsHeaders })
  }

  try {
    const authHeader = req.headers.get('Authorization')!

    // Client with service role key ONLY — for admin auth operations (createUser)
    const supabaseAdmin = createClient(supabaseUrl, supabaseServiceKey)

    // Client with service role key + user JWT — for RPC calls that need auth.uid()
    const supabaseUser = createClient(supabaseUrl, supabaseServiceKey, {
      global: { headers: { Authorization: authHeader } },
    })

    // Verify the caller is an admin
    const { data: caller, error: callerErr } = await supabaseUser.rpc('is_admin')
    if (callerErr || !caller) {
      return new Response(JSON.stringify({ error: 'Unauthorized: admin only' }), { status: 403, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
    }

    const { email, full_name, role = 'member', password } = await req.json()

    if (!email) {
      return new Response(JSON.stringify({ error: 'Email is required' }), { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
    }

    // Create the Auth user via the Admin API (service role only, no user JWT)
    const { data: createdUser, error: createError } = await supabaseAdmin.auth.admin.createUser({
      email,
      password,
      email_confirm: true,
      user_metadata: { full_name },
    })

    if (createError) {
      return new Response(JSON.stringify({ error: createError.message }), { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
    }

    // Create the profile record (upsert: trigger may have already created one)
    const { error: profileErr } = await supabaseAdmin
      .from('profiles')
      .upsert([{ id: createdUser.user.id, full_name, email, role }], { onConflict: 'id' })

    if (profileErr) {
      // Best-effort cleanup: remove the auth user if profile creation failed
      await supabaseAdmin.auth.admin.deleteUser(createdUser.user.id)
      return new Response(JSON.stringify({ error: profileErr.message }), { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
    }

    return new Response(JSON.stringify({ success: true, user: createdUser.user }), { status: 200, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
  } catch (err) {
    return new Response(JSON.stringify({ error: err.message }), { status: 500, headers: { ...corsHeaders, 'Content-Type': 'application/json' } })
  }
})