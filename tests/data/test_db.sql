-- Small, hand-made tennis database for tests. Mirrors the tables and columns server.py queries.
-- All ids, results, scores, seeds and ranks are made up.
--
-- Things worth knowing when writing tests against it:
--   * Two players share the name 'Sam Taylor' (A006 is ATP, W006 is WTA), for search_player's "returns every player".
--   * A005 (Carlos Alcaraz) and W005 (Iga Swiatek) have no matches.
--   * ATP and WTA editions of the same event share a tid ('2024-AO', '2024-WIM', '2025-RG'); the tour
--     column tells them apart, so joins must filter on tour.
--   * '2025-IW' is ATP only and '2025-WTAF' is WTA only.
--   * Head-to-heads: Djokovic-Nadal 1-2, Djokovic-Federer 3-0, Serena-Venus 2-0, Serena-Sharapova 1-1.
--   * Rankings has ATP players only, on two dates (2025-01-06 and 2025-11-10).

PRAGMA user_version = 3;

create table ATPMatches
    (tourney_id         integer,
     match_num          integer,
     wid                text,
     wseed              integer,
     wname              text,
     wrank              integer,
     wrank_points       integer,
     lid                text,
     lseed              integer,
     lname              text,
     lrank              integer,
     lrank_points       integer,
     score              text,
     best_of            integer,
     round              text,
     minutes            integer,
     w_ace              integer,
     w_df               integer,
     w_svpt             integer,
     w_1stIn            integer,
     w_1stWon           integer,
     w_2ndWon           integer,
     w_SvGms            integer,
     w_bpSaved          integer,
     w_bpFaced          integer,
     l_ace              integer,
     l_df               integer,
     l_svpt             integer,
     l_1stIn            integer,
     l_1stWon           integer,
     l_2ndWon           integer,
     l_SvGms            integer,
     l_bpSaved          integer,
     l_bpFaced          integer,
     primary key(tourney_id, match_num),
     foreign key (wid) references Players(pid),
     foreign key (lid) references Players(pid),
     foreign key (tourney_id) references Tournaments(tid)
);

create index idx_atp_wid   on ATPMatches(wid);
create index idx_atp_lid   on ATPMatches(lid);
create index idx_atp_wname on ATPMatches(wname);
create index idx_atp_lname on ATPMatches(lname);

create table WTAMatches
    (tourney_id         integer,
     match_num          integer,
     wid                text,
     wseed              integer,
     wname              text,
     wrank              integer,
     wrank_points       integer,
     lid                text,
     lseed              integer,
     lname              text,
     lrank              integer,
     lrank_points       integer,
     score              text,
     best_of            integer,
     round              text,
     minutes            integer,
     w_ace              integer,
     w_df               integer,
     w_svpt             integer,
     w_1stIn            integer,
     w_1stWon           integer,
     w_2ndWon           integer,
     w_SvGms            integer,
     w_bpSaved          integer,
     w_bpFaced          integer,
     l_ace              integer,
     l_df               integer,
     l_svpt             integer,
     l_1stIn            integer,
     l_1stWon           integer,
     l_2ndWon           integer,
     l_SvGms            integer,
     l_bpSaved          integer,
     l_bpFaced          integer,
     primary key(tourney_id, match_num),
     foreign key (wid) references Players(pid),
     foreign key (lid) references Players(pid),
     foreign key (tourney_id) references Tournaments(tid)
);

create index idx_wta_wid   on WTAMatches(wid);
create index idx_wta_lid   on WTAMatches(lid);
create index idx_wta_wname on WTAMatches(wname);
create index idx_wta_lname on WTAMatches(lname);

create table Tournaments
    (tid            integer,
     tour           text,
     name           text,
     surface        text,
     draw_size      text,
     tourney_level  text,
     indoor         boolean,
     date           date,
     primary key (tid, tour)
);

create table Players
    (pid            text,
     name           text,
     birthdate      text,
     height         integer,
     turned_pro      integer,
     birthplace     text,
     coaches        text,
     dominant_hand   text,
     backhand       text,
     nationality    text,
     primary key(pid)
);

create table Rankings
    (pid            text,
     rank           integer,
     points         integer,
     date           date,
     primary key(pid, date)
);

create index idx_rankings_date on Rankings(date);

create table Metadata
    (built_at           text,
     schema_version     text,
     last_tournament_date    text
);

create table TableCounts
    (table_name  text primary key,
     row_count   integer
);

INSERT INTO Metadata VALUES ('2025-11-10T06:00:00+00:00', '2025-11-03', '3');

INSERT INTO Players VALUES
    -- ATP
    ('A001', 'Novak Djokovic',  'SRB', '1987-05-22', 'Belgrade, Serbia'),
    ('A002', 'Rafael Nadal',    'ESP', '1986-06-03', 'Manacor, Spain'),
    ('A003', 'Roger Federer',   'SUI', '1981-08-08', 'Basel, Switzerland'),
    ('A004', 'Andy Murray',     'GBR', '1987-05-15', 'Glasgow, Scotland'),
    ('A005', 'Carlos Alcaraz',  'ESP', '2003-05-05', 'El Palmar, Spain'),
    ('A006', 'Sam Taylor',      'USA', '1999-02-11', NULL),
    -- WTA
    ('W001', 'Serena Williams', 'USA', '1981-09-26', 'Saginaw, Michigan, USA'),
    ('W002', 'Venus Williams',  'USA', '1980-06-17', 'Lynwood, California, USA'),
    ('W003', 'Maria Sharapova', 'RUS', '1987-04-19', 'Nyagan, Russia'),
    ('W004', 'Simona Halep',    'ROU', '1991-09-27', 'Constanta, Romania'),
    ('W005', 'Iga Swiatek',     'POL', '2001-05-31', 'Warsaw, Poland'),
    ('W006', 'Sam Taylor',      'AUS', '2000-10-04', NULL);

INSERT INTO Tournaments VALUES
    ('2024-AO',   'Australian Open', '2024-01-15', 'atp'),
    ('2024-AO',   'Australian Open', '2024-01-15', 'wta'),
    ('2024-WIM',  'Wimbledon',       '2024-07-01', 'atp'),
    ('2024-WIM',  'Wimbledon',       '2024-07-01', 'wta'),
    ('2025-IW',   'Indian Wells',    '2025-03-03', 'atp'),
    ('2025-RG',   'Roland Garros',   '2025-05-26', 'atp'),
    ('2025-RG',   'Roland Garros',   '2025-05-26', 'wta'),
    ('2025-WTAF', 'WTA Finals',      '2025-11-03', 'wta');

INSERT INTO ATPMatches VALUES
    -- 2024 Australian Open
    ('2024-AO',  1, 'R16', 'A004', 'Andy Murray',    8,    12,  'A006', 'Sam Taylor',     NULL, 87, '6-4 6-3 7-6(5)',       142),
    ('2024-AO',  2, 'QF',  'A001', 'Novak Djokovic', 1,    1,   'A004', 'Andy Murray',    8,    12, '6-3 6-2 6-4',          118),
    ('2024-AO',  3, 'SF',  'A001', 'Novak Djokovic', 1,    1,   'A003', 'Roger Federer',  3,    3,  '7-6(4) 6-4 6-3',       165),
    ('2024-AO',  4, 'F',   'A002', 'Rafael Nadal',   2,    2,   'A001', 'Novak Djokovic', 1,    1,  '6-7(3) 6-4 3-6 7-5 6-4', 291),
    -- 2024 Wimbledon
    ('2024-WIM', 1, 'QF',  'A003', 'Roger Federer',  2,    3,   'A004', 'Andy Murray',    6,    10, '6-4 6-4 6-2',          124),
    ('2024-WIM', 2, 'SF',  'A001', 'Novak Djokovic', 1,    1,   'A002', 'Rafael Nadal',   3,    2,  '6-3 3-6 7-6(2) 6-4',   210),
    ('2024-WIM', 3, 'F',   'A001', 'Novak Djokovic', 1,    1,   'A003', 'Roger Federer',  2,    3,  '7-6(5) 6-1 7-6(4)',    170),
    -- 2025 Indian Wells
    ('2025-IW',  1, 'R32', 'A006', 'Sam Taylor',     NULL, 64,  'A002', 'Rafael Nadal',   2,    2,  '7-5 6-7(6) 6-4',       178),
    ('2025-IW',  2, 'SF',  'A001', 'Novak Djokovic', 1,    1,   'A003', 'Roger Federer',  3,    4,  '6-4 6-4',              95),
    ('2025-IW',  3, 'F',   'A001', 'Novak Djokovic', 1,    1,   'A006', 'Sam Taylor',     NULL, 64, '6-2 6-1',              61),
    -- 2025 Roland Garros
    ('2025-RG',  1, 'QF',  'A002', 'Rafael Nadal',   2,    2,   'A004', 'Andy Murray',    9,    14, '6-1 6-2 6-3',          112),
    ('2025-RG',  2, 'SF',  'A002', 'Rafael Nadal',   2,    2,   'A003', 'Roger Federer',  4,    4,  '6-3 6-4 6-2',          131),
    ('2025-RG',  3, 'F',   'A002', 'Rafael Nadal',   2,    2,   'A001', 'Novak Djokovic', 1,    1,  '6-4 6-3 2-6 7-5',      224);

INSERT INTO WTAMatches VALUES
    -- 2024 Australian Open
    ('2024-AO',   1, 'QF', 'W001', 'Serena Williams', 1, 1, 'W004', 'Simona Halep',    5,    6,  '6-3 6-4',       84),
    ('2024-AO',   2, 'SF', 'W001', 'Serena Williams', 1, 1, 'W002', 'Venus Williams',  4,    5,  '6-4 7-5',       96),
    ('2024-AO',   3, 'SF', 'W003', 'Maria Sharapova', 2, 2, 'W006', 'Sam Taylor',      NULL, 71, '6-1 6-2',       58),
    ('2024-AO',   4, 'F',  'W003', 'Maria Sharapova', 2, 2, 'W001', 'Serena Williams', 1,    1,  '4-6 6-3 6-4',   142),
    -- 2024 Wimbledon
    ('2024-WIM',  1, 'SF', 'W002', 'Venus Williams',  3, 4, 'W003', 'Maria Sharapova', 2,    2,  '7-6(3) 6-4',    101),
    ('2024-WIM',  2, 'F',  'W001', 'Serena Williams', 1, 1, 'W002', 'Venus Williams',  3,    4,  '6-2 6-4',       79),
    -- 2025 Roland Garros
    ('2025-RG',   1, 'SF', 'W004', 'Simona Halep',    3, 3, 'W001', 'Serena Williams', 1,    1,  '6-4 3-6 6-3',   131),
    ('2025-RG',   2, 'F',  'W004', 'Simona Halep',    3, 3, 'W003', 'Maria Sharapova', 2,    2,  '6-2 6-3',       77),
    -- 2025 WTA Finals
    ('2025-WTAF', 1, 'RR', 'W001', 'Serena Williams', 1, 1, 'W003', 'Maria Sharapova', 3,    3,  '6-3 6-3',       74),
    ('2025-WTAF', 2, 'F',  'W001', 'Serena Williams', 1, 1, 'W004', 'Simona Halep',    2,    2,  '7-5 6-4',       98);

INSERT INTO Rankings VALUES
    ('2025-01-06', 1, 'A001', 11055),
    ('2025-01-06', 2, 'A002', 9230),
    ('2025-01-06', 3, 'A003', 7600),
    ('2025-01-06', 4, 'A004', 4120),
    ('2025-01-06', 5, 'A005', 3900),
    ('2025-11-10', 1, 'A002', 10480),
    ('2025-11-10', 2, 'A001', 10150),
    ('2025-11-10', 3, 'A005', 6200),
    ('2025-11-10', 4, 'A003', 5300),
    ('2025-11-10', 5, 'A006', 3010);
