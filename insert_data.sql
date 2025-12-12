--------------------------------------------------
-- LAB_MEMBER
--------------------------------------------------
INSERT INTO LAB_MEMBER (MID, NAME, JOINDATE, MTYPE, MENTOR) VALUES
 (1, 'Dr. Smith',   '2018-09-01', 'faculty',      NULL),
 (2, 'Dr. Johnson', '2020-01-15', 'faculty',      NULL),
 (3, 'Alice Lee',   '2023-01-10', 'student',      1),
 (4, 'Bob Patel',   '2022-09-01', 'student',      1),
 (5, 'Carol Kim',   '2023-02-05', 'student',      2),
 (6, 'Ethan Wong',  '2021-05-10', 'collaborator', NULL),
 (7, 'Diana Cruz',  '2024-01-12', 'student',      2);

--------------------------------------------------
-- FACULTY
--------------------------------------------------
INSERT INTO FACULTY (MID, DEPARTMENT) VALUES
 (1, 'Computer Science'),
 (2, 'Information Technology');

--------------------------------------------------
-- STUDENT
--------------------------------------------------
INSERT INTO STUDENT (MID, SID, LEVEL, MAJOR) VALUES
 (3, 'S12345', 'Graduate', 'CS'),
 (4, 'S12346', 'Senior',   'CS'),
 (5, 'S12347', 'Junior',   'IT'),
 (7, 'S12348', 'Graduate', 'Data Science');

--------------------------------------------------
-- COLLABORATOR
--------------------------------------------------
INSERT INTO COLLABORATOR (MID, AFFILIATION, BIOGRAPHY) VALUES
 (6, 'XYZ Research Institute', 'Works on AI for healthcare.');

--------------------------------------------------
-- PROJECT
--------------------------------------------------
INSERT INTO PROJECT (PID, TITLE, SDATE, EDATE, EDURATION, LEADER, STATUS) VALUES
 (101, 'AI for Healthcare',  '2023-01-01', NULL,          24, 1, 'active'),
 (102, 'Network Security',   '2022-06-01', '2023-12-31',  18, 2, 'completed'),
 (103, 'IoT Smart Lab',      '2024-01-01', NULL,          12, 1, 'active');

--------------------------------------------------
-- GRANTS
--------------------------------------------------
INSERT INTO GRANTS (GID, SOURCE, BUDGET, STARTDATE, DURATION) VALUES
 (201, 'NSF',    200000, '2022-01-01', 36),
 (202, 'NIH',    150000, '2023-06-01', 24),
 (203, 'Google',  80000, '2024-01-01', 12);

--------------------------------------------------
-- FUNDS
--------------------------------------------------
INSERT INTO FUNDS (GID, PID) VALUES
 (201, 101),  -- NSF funds AI for Healthcare
 (202, 101),  -- NIH also funds AI for Healthcare
 (201, 102),  -- NSF funds Network Security
 (203, 103);  -- Google funds IoT Smart Lab

--------------------------------------------------
-- WORKS
--------------------------------------------------
INSERT INTO WORKS (PID, MID, ROLE, HOURS) VALUES
 (101, 1, 'Leader',              5),
 (101, 3, 'Research Assistant', 15),
 (101, 4, 'Research Assistant', 10),
 (102, 2, 'Leader',              5),
 (102, 5, 'Developer',          12),
 (103, 1, 'Leader',              5),
 (103, 7, 'Analyst',            15),
 (103, 6, 'External collaborator', 5);

--------------------------------------------------
-- EQUIPMENT
--------------------------------------------------
INSERT INTO EQUIPMENT (EID, ETYPE, ENAME, STATUS, PDATE) VALUES
 (301, 'Server',  'GPU Server 1', 'available', '2021-03-01'),
 (302, 'Server',  'GPU Server 2', 'in use',    '2022-05-15'),
 (303, 'Printer', '3D Printer',   'available', '2020-10-10'),
 (304, 'Device',  'VR Headset',   'retired',   '2019-02-02');

--------------------------------------------------
-- USES
--------------------------------------------------
INSERT INTO USES (MID, EID, SDATE, EDATE, PURPOSE) VALUES
 (3, 302, '2024-02-01', NULL,         'Deep learning training'),
 (4, 302, '2024-02-10', NULL,         'Model experiments'),
 (5, 301, '2024-01-05', '2024-01-20', 'Data preprocessing');

--------------------------------------------------
-- PUBLICATION
--------------------------------------------------
INSERT INTO PUBLICATION (PID, TITLE, VENUE, DATE, DOI) VALUES
 (401, 'AI for Medical Diagnosis', 'NeurIPS',      '2023-12-01', '10.1000/xyz123'),
 (402, 'Secure IoT Networks',      'IEEE S&P',     '2024-05-01', NULL),
 (403, 'Student Research in CS',   'Student Conf', '2023-04-01', NULL);

--------------------------------------------------
-- PUBLISHES (authorship)
--------------------------------------------------
INSERT INTO PUBLISHES (MID, PID, SDATE, EDATE, PURPOSE) VALUES
 (1, 401, '2022-01-01', NULL, 'PI / senior author'),
 (3, 401, '2022-03-01', NULL, 'Main experiments'),
 (2, 402, '2023-01-01', NULL, 'PI / senior author'),
 (4, 402, '2023-02-01', NULL, 'Implementation'),
 (5, 403, '2022-09-01', NULL, 'Student project'),
 (7, 403, '2022-10-01', NULL, 'Data analysis');
