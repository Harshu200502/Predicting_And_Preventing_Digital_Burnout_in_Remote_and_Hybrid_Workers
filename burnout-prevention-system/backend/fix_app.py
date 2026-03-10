import re

path = r"c:\DP\burnout-prevention-system\frontend\src\App.jsx"
with open(path, 'r', encoding='utf-8') as f:
    code = f.read()

code = code.replace('dailyTasks', 'routine')
code = code.replace('setDailyTasks', 'setRoutine')
code = code.replace('response.data.schedule', 'response.data.optimized_routine')

old_chain = "className={`chain-item ${t.type === 0 ? 'work-item' : 'break-item'} glass ${overloadedTasks.has(t.id) ? 'overload-zone' : ''}`}"
new_chain = "className={`chain-item ${t.type === 0 ? 'work-item' : 'break-item'} glass ${overloadedTasks.has(t.id) ? 'overload-zone' : ''} ${t.is_injected ? 'injected-break' : ''}`}"
code = code.replace(old_chain, new_chain)

with open(path, 'w', encoding='utf-8') as f:
    f.write(code)

print("App.jsx updated perfectly.")
