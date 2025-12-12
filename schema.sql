PRAGMA foreign_keys = OFF;

-- Drop tables in child-to-parent order
DROP TABLE IF EXISTS PUBLISHES;
DROP TABLE IF EXISTS PUBLICATION;
DROP TABLE IF EXISTS USES;
DROP TABLE IF EXISTS EQUIPMENT;
DROP TABLE IF EXISTS WORKS;
DROP TABLE IF EXISTS FUNDS;
DROP TABLE IF EXISTS GRANTS;
DROP TABLE IF EXISTS PROJECT;
DROP TABLE IF EXISTS COLLABORATOR;
DROP TABLE IF EXISTS STUDENT;
DROP TABLE IF EXISTS FACULTY;
DROP TABLE IF EXISTS LAB_MEMBER;

PRAGMA foreign_keys = ON;

--------------------------------------------------
-- LAB_MEMBER: main entity for all people
--------------------------------------------------
CREATE TABLE LAB_MEMBER (
    MID        INTEGER PRIMARY KEY,        -- we will assign IDs explicitly
    NAME       TEXT NOT NULL,
    JOINDATE   TEXT NOT NULL,   -- 'YYYY-MM-DD'
    MTYPE      TEXT NOT NULL,   -- 'faculty', 'student', 'collaborator'
    MENTOR     INTEGER,         -- MID of mentor, can be NULL
    FOREIGN KEY (MENTOR) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- FACULTY: subtype of LAB_MEMBER
--------------------------------------------------
CREATE TABLE FACULTY (
    MID         INTEGER PRIMARY KEY,
    DEPARTMENT  TEXT NOT NULL,
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- STUDENT: subtype of LAB_MEMBER
--------------------------------------------------
CREATE TABLE STUDENT (
    MID     INTEGER PRIMARY KEY,
    SID     TEXT NOT NULL,
    LEVEL   TEXT NOT NULL,   -- 'junior', 'senior', 'graduate', etc.
    MAJOR   TEXT NOT NULL,
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- COLLABORATOR: subtype of LAB_MEMBER
--------------------------------------------------
CREATE TABLE COLLABORATOR (
    MID          INTEGER PRIMARY KEY,
    AFFILIATION  TEXT NOT NULL,
    BIOGRAPHY    TEXT,
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- PROJECT
--------------------------------------------------
CREATE TABLE PROJECT (
    PID        INTEGER PRIMARY KEY,
    TITLE      TEXT NOT NULL,
    SDATE      TEXT NOT NULL,   -- start date
    EDATE      TEXT,            -- end date, NULL if ongoing
    EDURATION  INTEGER,         -- expected duration (e.g., months)
    LEADER     INTEGER NOT NULL, -- FK to LAB_MEMBER (should be faculty in app logic)
    STATUS     TEXT NOT NULL DEFAULT 'active',  -- added for Deliverable 3
    FOREIGN KEY (LEADER) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- GRANTS
--------------------------------------------------
CREATE TABLE GRANTS (
    GID        INTEGER PRIMARY KEY,
    SOURCE     TEXT NOT NULL,
    BUDGET     REAL,
    STARTDATE  TEXT,
    DURATION   INTEGER          -- months
);

--------------------------------------------------
-- FUNDS: which grant funds which project (many-to-many)
--------------------------------------------------
CREATE TABLE FUNDS (
    GID  INTEGER NOT NULL,
    PID  INTEGER NOT NULL,
    PRIMARY KEY (GID, PID),
    FOREIGN KEY (GID) REFERENCES "GRANTS"(GID),
    FOREIGN KEY (PID) REFERENCES PROJECT(PID)
);

--------------------------------------------------
-- WORKS: member works on project with role & weekly hours
--------------------------------------------------
CREATE TABLE WORKS (
    PID    INTEGER NOT NULL,
    MID    INTEGER NOT NULL,
    ROLE   TEXT,
    HOURS  INTEGER,
    PRIMARY KEY (PID, MID),
    FOREIGN KEY (PID) REFERENCES PROJECT(PID),
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID)
);

--------------------------------------------------
-- EQUIPMENT
--------------------------------------------------
CREATE TABLE EQUIPMENT (
    EID     INTEGER PRIMARY KEY,
    ETYPE   TEXT,          -- equipment type
    ENAME   TEXT NOT NULL,
    STATUS  TEXT NOT NULL, -- 'available', 'in use', 'retired'
    PDATE   TEXT           -- purchase date
);

--------------------------------------------------
-- USES: equipment usage by members
--------------------------------------------------
CREATE TABLE USES (
    MID      INTEGER NOT NULL,
    EID      INTEGER NOT NULL,
    SDATE    TEXT NOT NULL,
    EDATE    TEXT,
    PURPOSE  TEXT,
    PRIMARY KEY (MID, EID, SDATE),
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID),
    FOREIGN KEY (EID) REFERENCES EQUIPMENT(EID)
);

--------------------------------------------------
-- PUBLICATION
--------------------------------------------------
CREATE TABLE PUBLICATION (
    PID     INTEGER PRIMARY KEY,
    TITLE   TEXT NOT NULL,
    VENUE   TEXT,
    DATE    TEXT,    -- store as 'YYYY-MM-01' for month/year
    DOI     TEXT
);

--------------------------------------------------
-- PUBLISHES: authorship relationship (lab member <-> publication)
--------------------------------------------------
CREATE TABLE PUBLISHES (
    MID      INTEGER NOT NULL,
    PID      INTEGER NOT NULL,   -- references PUBLICATION.PID
    SDATE    TEXT,
    EDATE    TEXT,
    PURPOSE  TEXT,
    PRIMARY KEY (MID, PID),
    FOREIGN KEY (MID) REFERENCES LAB_MEMBER(MID),
    FOREIGN KEY (PID) REFERENCES PUBLICATION(PID)
);
