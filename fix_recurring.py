c = open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', encoding='utf-8', errors='ignore').read()

old_func = """function saveHolidays(){db.holidays=document.getElementById('holidayInput').value.split(/\\s+/).map(x=>x.trim()).filter(x=>/^\\d{4}-\\d\\d-\\d\\d$/.test(x));save();refresh();toast('Holiday calendar saved.')}"""

new_code = """async function generateOccurrences(){if(!authMode)return;try{let templates=await sbRest('task_templates?is_active=eq.true&select=*',{method:'GET',prefer:'return=representation'});if(!Array.isArray(templates))return;let existing=await sbRest('task_occurrences?select=template_id,scheduled_for',{method:'GET',prefer:'return=representation'});let existingSet=new Set((existing||[]).map(o=>o.template_id+'|'+o.scheduled_for));let now=new Date();now.setHours(0,0,0,0);let maxDate=new Date(now);maxDate.setDate(maxDate.getDate()+90);let holidays=db.holidays||[];let toInsert=[];for(let t of templates){// Recurrence is anchored to the template's starts_on so the daily/weekly/monthly/yearly cadence
// stays aligned with the original schedule. Do NOT reset start to today.
let start=new Date(t.starts_on+'T12:00:00');let cadence=t.cadence;let date=new Date(start);while(date<=maxDate){let isoDate=date.getFullYear()+'-'+String(date.getMonth()+1).padStart(2,'0')+'-'+String(date.getDate()).padStart(2,'0');let key=t.id+'|'+isoDate;if(date>=now&&!existingSet.has(key)){let adjusted=new Date(date);while(adjusted.getDay()===0||holidays.includes(isoDate)){adjusted.setDate(adjusted.getDate()-1);}let adjIso=adjusted.getFullYear()+'-'+String(adjusted.getMonth()+1).padStart(2,'0')+'-'+String(adjusted.getDate()).padStart(2,'0');toInsert.push({template_id:t.id,assigned_to:t.assigned_to,scheduled_for:isoDate,due_on:adjIso,status:'open',active_seconds:0});}if(cadence==='daily')date.setDate(date.getDate()+1);else if(cadence==='weekly')date.setDate(date.getDate()+7);else if(cadence==='monthly')date.setMonth(date.getMonth()+1);else if(cadence==='yearly')date.setFullYear(date.getFullYear()+1);else break;}}if(toInsert.length)await sbRest('task_occurrences',{method:'POST',body:toInsert,prefer:'return=minimal'});}catch(e){console.log('Occurrence generation skipped:'+e.message)}}
function saveHolidays(){db.holidays=document.getElementById('holidayInput').value.split(/\\s+/).map(x=>x.trim()).filter(x=>/^\\d{4}-\\d\\d-\\d\\d$/.test(x));save();refresh();toast('Holiday calendar saved.')}"""

idx = c.find(old_func)
print('Found old function:', idx >= 0)
if idx >= 0:
    c = c[:idx] + new_code + c[idx + len(old_func):]
    open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', 'w', encoding='utf-8').write(c)
    print('File updated successfully')
else:
    print('Could not find exact match')
    # Show what's actually there
    idx2 = c.find('function saveHolidays')
    if idx2 >= 0:
        print('Actual text:', repr(c[idx2:idx2+250]))