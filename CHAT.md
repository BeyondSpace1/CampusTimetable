# Local timetable search

Ask “Shou lab 6”, “Show LAB 06”, “lab-006” or “What is the utilisation of Lab 6?”. Follow up with “What about Friday?” or “When is it free?”. Free gaps are room-only candidates. Chat includes direct bookings and the shared activities used in the weekly room grid. The daily cap, excluded blocks and Saturday rules apply to utilisation. Direct counts cover all selected bookings.

A small local character n-gram TF-IDF index fits the current timetable vocabulary for suggestions. The included local model can route read-only queries without a network connection. Typo correction only applies to lookups. Review every proposed edit.

# Admin chat and exports

Sign in as an administrator and open Admin chat. Type one request at a time. Start by looking up the session ID. Examples use illustrative IDs.

| Goal | Example |
| --- | --- |
| Find | What's in Lab 6 on Monday? |
| Look up a teacher | Who teaches SEC Tech? |
| Inspect one session | Show #42 |
| Follow up on a single result | Move it to Tuesday P3 in LAB 7 |
| Add a fixed session | Add Circuits for ECE:III-A with JK in LAB 15 on Friday P2 for 2 periods |
| Let the planner choose | Add Circuits for ECE:III-A with JK in LAB 15 |
| Edit | Change teacher of #42 to RB |
| Rename | Change subject of #42 to Electronics |
| Exchange start times | Swap #42 and #51 |
| Remove | Delete #42 |
| Set unavailability | Block faculty JK on Monday P1 through P3 |
| Check | Show clashes |
| Reschedule | Repair clashes |

Use the existing group and teacher codes. Search results show up to 40 matches. Counts describe sessions and scheduled periods. Room utilisation is shown in Rooms.

Read the whole preview. The planner may move other classes to fix an existing conflict. Click Approve and apply and confirm only if every change is correct. Previews expire after 15 minutes or a change in revision. Use Planner to undo before another timetable edit. Fixed additions create a lock. Remove the corresponding lock through Planner before editing it. Closing chat clears visible messages.

## Working with local files

Attach one trusted file up to 2 MB. Try “Show the file” and “Find DBMS in the file”. This searches extracted lines. PDF needs selectable text and at most 25 pages. TXT and CSV need UTF-8. Convert scans separately. Remove the attachment when done. It is sent to the timetable host with each message while selected. The app stores proposed schedules temporarily and saves approved edits. It does not archive original uploads.

For “Import file”, use Import_template.csv, the first Excel worksheet (.xlsx) or a Word table (.docx) with the same header. Enter up to 60 changes. Use plain values. For example,

    action,id,course,group,teacher,room,day,start,length,count
    add,,Circuits,ECE:III-A,JK,LAB 15,Fri,2,2,1
    update,42,,,RB,,,,,
    delete,51,,,,,,,,

Add requires course, group, teacher and room. Leave both day and start empty for automatic placement. Length is in periods. Count is for repeated automatic additions. Updates require an ID and only the changed fields. Use each existing ID once. Review before applying. Free-form notes and PDFs are searchable references only.

## Word and PDF

Select the room, faculty, section or subject and click Word (.docx) or PDF. Word tables are editable offline. Editing a downloaded copy leaves the database unchanged. For bulk changes use the import template. If components are missing, relaunch with package access to install addons.txt. Browser printing and CSV remain available.

## Optional language model

The built-in interpreter handles the patterns above offline. For other phrasing, an administrator can run Ollama with a locally installed offline model on the host at 127.0.0.1 port 11434, set SIT_CHAT_MODEL to the model name before launching and prefix a request with AI: followed by a space. Only the typed request is sent to that service. Check its data handling before enabling it. This experimental translator can misinterpret intent. Verify every preview. The separate Ollama model is not bundled.
