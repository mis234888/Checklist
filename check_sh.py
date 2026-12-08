c = open('c:\\Users\\Sunil Kumar\\Downloads\\checklist new\\index.html', encoding='utf-8', errors='ignore').read()
idx2 = c.find('function saveHolidays')
print('Function saveHolidays at:', idx2)
if idx2 >= 0:
    print(c[idx2:idx2+250])
else:
    print('Not found - checking for saveHolidays(')
    idx = c.find('saveHolidays(')
    print('saveHolidays( at:', idx)
    if idx >= 0:
        print(c[max(0,idx-100):idx+100])