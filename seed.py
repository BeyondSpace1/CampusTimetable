"""Fictional examples for a fresh local database."""
records = []

def add(day, start, length, group, course, teacher, room):
    records.append(dict(id=len(records)+1, day=day, start=start, length=length,
                        group=group, course=course, teacher=teacher, room=room))

for i, (course, teacher, group) in enumerate([
    ('Robotics', 'T01', 'II-A'), ('Web design', 'T02', 'IV-B'),
    ('Simulation', 'T03', 'VI-C'), ('Digital logic', 'T04', 'II-D'),
    ('Databases', 'T05', 'IV-E')]):
    add(i, 1, 2, group+'1', course, teacher, 'LAB 6')
    add(i, 1, 2, group+'2', 'Studio', 'T06', 'LAB 7')
    add(i, 3, 1, group, course, teacher, 'CL-101')
    add(i, 6, 2, group+'2', course, teacher, 'LAB 6')
    add(i, 6, 2, group+'1', 'Studio', 'T06', 'LAB 7')
    add(i, 8, 1, group, 'Seminar', 'T07', 'LAB 6')
add(0, 3, 2, 'VI-C', 'PBL', '-', '-')
add(2, 4, 1, 'II-A', 'Mentoring', '-', '-')
add(5, 1, 4, 'IV-B', 'Industry engagement', '-', '-')
