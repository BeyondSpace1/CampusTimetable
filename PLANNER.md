# CampusTimetable 2.6.0-beta.3 · Administrator guide

## First run
Follow GETTING_STARTED.md. The built-in solver works without additional downloads. OR-Tools is optional and used when importable. No timetable data is sent to an AI provider.

Use the authenticated application at http://127.0.0.1:8765. Demo.html is a fictional viewer without the planner or institutional printing. Only administrators can plan or approve. Start with a copy of the database if you want to practise.

## Repair a timetable
1. Choose Planner and leave new requests empty. Inspect the availability rules before previewing. The original data has two Saturday conflicts where UM/SIF are assigned to two rooms simultaneously. The planner treats both codes as required. Check with the coordinator whether the original pair actually means alternative teachers.
2. Choose Preview timetable. The engine first releases affected meetings and new requests. If necessary it reconsiders all movable bookings. No live session changes during preview.
3. Review every row, including moves outside your department. Check working hours, staff availability, room equipment, seats and elective participation. For example a free Saturday afternoon does not imply that staff are available. Block closed hours before solving.
4. Apply plan and rules only after review. Previews last 15 minutes, are bound to the current login and are invalidated by a new schedule revision. Another preview replaces the prior preview for that login.
5. Undo last plan restores the previous timetable and rules only until the next schedule edit. It can restore previous conflicts. There is no automatic publication or notification.

## New resources and departments
Select Add request for each new subject and group. ECE:III-A means department ECE, semester III, section A. II-A is the existing CSE convention. A1 and A2 denote parallel batches. I through VIII are supported. Faculty and room identifiers are campus-wide. Use one consistent code per person and physical room. Use LAB 15 for a new lab or CL-206 for a classroom. Use a comma only in eligibility lists. JK/LM means both faculty must attend.

Periods is the consecutive duration. Per week is the number of new meetings to create. Separate days are preferred. Blank slots use Monday through Friday. A fixed request such as Wed 3 is one meeting and adds a lock on approval. To change it later, remove the lock line and approve the updated rules. Resources appear through bookings, not a separate inventory. Entering a recurring request again adds more meetings.

## Rules
Edit the example values before preview. One rule per line. Blocks use the inclusive final period. Rules are saved on approval. Examples are independent.

    faculty | T01 | Wed 2 | 4
    room | LAB 6 | Mon 1 | 3
    group | ECE:III-A | Fri 6 | 8
    closed | Sat 9 | 10
    teachers | ECE | Circuits | JK, LM
    rooms | ECE | Circuits | LAB 15, LAB 16
    lock | 42

The first three lines reserve time for faculty, a room or a group. The fourth closes the campus for all meetings in the stated period range. Eligibility lists apply to every session of that subject in that department, replacing original choices. Include existing codes to keep them available. Only add rooms with adequate capacity and equipment and qualified faculty. Without a list the existing assignment stays unchanged. Use current bookings to find session IDs. Spelling matters. An unknown code may not match anything.

## What the solver checks
The local engine checks teacher teams, rooms, sections and batches, availability, locks, course eligibility, continuous duration and the eight-period weekday ceiling on counted resource loads. It prefers fewer edits, keeps existing Saturday sessions on Saturday and weekday sessions on weekdays, and avoids lunch for new placements. Lunch defaults to P5, with P6 for Monday CSE II and IV and Thursday II-B. Existing placements are preserved where possible. Tests with “test” in the name and room-free activities stay fixed in automatic planning. Lock additional fixed events explicitly. The solver does not coordinate parallel options as compulsory simultaneous events.

Shared @ groups block regular sessions for that department and semester. Different @ codes are treated as different groups. No student roster is available. Do not assume that overlapping electives are compatible for every student. Missing resources marked with a dash cannot be checked. Confirm staff codes, individual availability, travel, seating, accreditation rules and workload policy independently. Reported lab utilisation includes indicative shared activities that do not reserve every lab.

One search runs at a time. The engine accepts 60 requests, 2,000 total meetings and 65,000 candidate placements per search. Search time is limited. The built-in engine uses bounded backtracking and may propose more changes than CP-SAT. A timeout is not proof of infeasibility. Reduce choices or split requests if needed. A feasible preview is not guaranteed to be globally optimal. Apply rechecks the complete proposal and writes a single revision. The authenticated server uses a local database. Protect the host and backups.

## Printing
Use Print / PDF, A4 landscape, 100% scale and browser headers and footers off. The institutional header, logo and CSE HOD attribution follow the supplied template. The subject table expands with semester data. The lunch column remains available for real bookings. Subject periods include parallel sections and Saturdays, separate from weekday utilisation. Very dense custom schedules may need the semester filter or a smaller print scale. PDF samples are snapshots.
