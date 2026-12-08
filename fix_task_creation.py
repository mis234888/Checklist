c = open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', encoding='utf-8', errors='ignore').read()

# Find saveHolidays function - use the exact representation from the file
old_func = "function saveHolidays(){db.holidays=document.getElementById('holidayInput').value.split(/\\\\s+/).map(x=>x.trim()).filter(x=>/^\\\\d{4}-\\\\d\\\\d-\\\\d\\\\d$/.test(x));save();refresh();toast('Holiday calendar saved.')}"

new_code = """document.getElementById('taskForm').onsubmit=async e=>{e.preventDefault();let f=new FormData(e.target);let title=f.get('title').trim();let description=f.get('description').trim();let steps=f.get('steps').split('\\\\n').map(x=>x.trim()).filter(Boolean);let userId=f.get('userId');let frequency=f.get('frequency');let due=adjustedDue(f.get('due'));let estimate=Number(f.get('estimate'))||0;let priority=f.get('priority');let now=new Date().toISOString();if(authMode){try{let tr=await sbRest('task_templates',{method:'POST',body:{title,instructions:description,assigned_to:userId,created_by:authProfile.id,cadence:frequency.toLowerCase(),starts_on:due,estimated_minutes:estimate||null,priority},prefer:'return=representation'});let template=Array.isArray(tr)?tr[0]:tr;let occ=await sbRest('task_occurrences',{method:'POST',body:{template_id:template.id,assigned_to:userId,scheduled_for:due,due_on:due,status:'open'},prefer:'return=representation'});let occurrence=Array.isArray(occ)?occ[0]:occ;if(steps.length)await sbRest('task_checklist_items',{method:'POST',body:steps.map((label,position)=>({occurrence_id:occurrence.id,label,position,is_done:false,created_at:now})),prefer:'return=representation'});await sbRest('task_events',{method:'POST',body:{occurrence_id:occurrence.id,actor_id:authProfile.id,event_type:'created',details:{}},prefer:'return=minimal'});await loadCloudData();closeModal('taskModal');refresh();navigate('tasks');toast('Assignment created and saved to Supabase.')}catch(err){toast('Could not create task in Supabase: '+err.message)}}else{db.tasks.unshift({id:uid(),title,description,checklist:steps.map(text=>({text,done:false})),comments:[],activity:[{text:'Assignment created',at:now,by:me().name}],userId,due,originalDue:f.get('due'),frequency,status:'open',priority,estimate,spent:0,created:iso(today)});save();closeModal('taskModal');refresh();navigate('tasks');toast('Assignment created.')}}
function saveHolidays(){db.holidays=document.getElementById('holidayInput').value.split(/\\\\s+/).map(x=>x.trim()).filter(x=>/^\\\\d{4}-\\\\d\\\\d-\\\\d\\\\d$/.test(x));save();refresh();toast('Holiday calendar saved.')}"""

idx = c.find(old_func)
print('Found old function:', idx >= 0)
if idx >= 0:
    c = c[:idx] + new_code + c[idx + len(old_func):]
    open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', 'w', encoding='utf-8').write(c)
    print('File updated successfully')
else:
    print('Could not find the saveHolidays function')
    # Try to find a partial match
    idx2 = c.find('saveHolidays')
    print('saveHolidays found at:', idx2)
    if idx2 >= 0:
        print('Context:', c[idx2:idx2+200])
