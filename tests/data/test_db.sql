-- Small, hand-made tennis database for tests. Uses the schema from tennis-data-pipeline.
-- All ids, results, scores, seeds and ranks are made up.
--
-- Things worth knowing when writing tests against it:
--   * Two players share the name 'Sam Taylor' (A006 is ATP, W006 is WTA), for search_player's "returns every player".
--   * A005 (Carlos Alcaraz) and W005 (Iga Swiatek) have no matches.
--   * ATP and WTA editions of the same event share a tid (2024580 Australian Open, 2024540 Wimbledon,
--     2025520 Roland Garros); the tour column tells them apart, so joins must filter on tour.
--   * 2025404 (Indian Wells) is ATP only and 2025808 (WTA Finals) is WTA only.
--   * Serve stats are NULL for ATP (2025404, 1) and WTA (2024580, 3), as when stats weren't recorded.
--   * Head-to-heads: Djokovic-Nadal 1-2, Djokovic-Federer 3-0, Serena-Venus 2-0, Serena-Sharapova 1-1.
--   * Rankings has ATP players only, on two dates (2025-01-06 and 2025-11-10).
--   * Spain (ESP) has 6 players ranked on 2025-11-10, more than best_national_players' default of 5:
--     Nadal 1, Alcaraz 3, Davidovich Fokina 6, Jodar 7, Carreno Busta 8, Bautista Agut 9.
--     Bautista Agut (6) and Carreno Busta (7) were ranked differently on 2025-01-06.
--   * A007-A010 have no matches. A009 (Rafael Jodar) has a NULL birthdate and birthplace.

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

INSERT INTO Metadata (built_at, schema_version, last_tournament_date) VALUES
    ('2025-11-10T06:00:00+00:00', '3', '2025-11-03');

INSERT INTO Players (pid, name, birthdate, height, turned_pro, birthplace, coaches, dominant_hand, backhand, nationality) VALUES
    -- ATP
    ('A001', 'Novak Djokovic', '1987-05-22', 188, 2003, 'Belgrade, Serbia', 'Marian Vajda, Goran Ivanisevic', 'R', 'Two-Handed', 'SRB'),
    ('A002', 'Rafael Nadal', '1986-06-03', 185, 2001, 'Manacor, Spain', 'Carlos Moya', 'L', 'Two-Handed', 'ESP'),
    ('A003', 'Roger Federer', '1981-08-08', 185, 1998, 'Basel, Switzerland', 'Severin Luthi, Ivan Ljubicic', 'R', 'One-Handed', 'SUI'),
    ('A004', 'Andy Murray', '1987-05-15', 191, 2005, 'Glasgow, Scotland', 'Ivan Lendl', 'R', 'Two-Handed', 'GBR'),
    ('A005', 'Carlos Alcaraz', '2003-05-05', 183, 2018, 'El Palmar, Spain', 'Juan Carlos Ferrero', 'R', 'Two-Handed', 'ESP'),
    ('A006', 'Sam Taylor', '1999-02-11', NULL, NULL, NULL, NULL, 'R', NULL, 'USA'),
    ('A007', 'Alejandro Davidovich Fokina', '1999-06-05', 183, 2017, 'Rincon de la Victoria, Spain', NULL, 'R', 'Two-Handed', 'ESP'),
    ('A008', 'Pablo Carreno Busta', '1991-07-12', 188, 2009, 'Gijon, Spain', NULL, 'R', 'Two-Handed', 'ESP'),
    ('A009', 'Rafael Jodar', NULL, NULL, NULL, NULL, NULL, 'R', 'Two-Handed', 'ESP'),
    ('A010', 'Roberto Bautista Agut', '1988-04-14', 183, 2005, 'Castellon, Spain', NULL, 'R', 'Two-Handed', 'ESP'),
    -- WTA
    ('W001', 'Serena Williams', '1981-09-26', 175, 1995, 'Saginaw, Michigan, USA', 'Patrick Mouratoglou', 'R', 'Two-Handed', 'USA'),
    ('W002', 'Venus Williams', '1980-06-17', 185, 1994, 'Lynwood, California, USA', 'David Witt', 'R', 'Two-Handed', 'USA'),
    ('W003', 'Maria Sharapova', '1987-04-19', 188, 2001, 'Nyagan, Russia', 'Sven Groeneveld', 'R', 'Two-Handed', 'RUS'),
    ('W004', 'Simona Halep', '1991-09-27', 168, 2006, 'Constanta, Romania', 'Darren Cahill', 'R', 'Two-Handed', 'ROU'),
    ('W005', 'Iga Swiatek', '2001-05-31', 176, 2016, 'Warsaw, Poland', 'Wim Fissette', 'R', 'Two-Handed', 'POL'),
    ('W006', 'Sam Taylor', '2000-10-04', NULL, NULL, NULL, NULL, 'L', 'Two-Handed', 'AUS');

INSERT INTO Tournaments (tid, tour, name, surface, draw_size, tourney_level, indoor, date) VALUES
    (2024580, 'atp', 'Australian Open', 'Hard', '128', 'G', 0, '2024-01-15'),
    (2024580, 'wta', 'Australian Open', 'Hard', '128', 'G', 0, '2024-01-15'),
    (2024540, 'atp', 'Wimbledon', 'Grass', '128', 'G', 0, '2024-07-01'),
    (2024540, 'wta', 'Wimbledon', 'Grass', '128', 'G', 0, '2024-07-01'),
    (2025404, 'atp', 'Indian Wells', 'Hard', '96', 'M', 0, '2025-03-03'),
    (2025520, 'atp', 'Roland Garros', 'Clay', '128', 'G', 0, '2025-05-26'),
    (2025520, 'wta', 'Roland Garros', 'Clay', '128', 'G', 0, '2025-05-26'),
    (2025808, 'wta', 'WTA Finals', 'Hard', '8', 'F', 1, '2025-11-03');

INSERT INTO ATPMatches (tourney_id, match_num, wid, wseed, wname, wrank, wrank_points, lid, lseed, lname, lrank, lrank_points, score, best_of, round, minutes, w_ace, w_df, w_svpt, w_1stIn, w_1stWon, w_2ndWon, w_SvGms, w_bpSaved, w_bpFaced, l_ace, l_df, l_svpt, l_1stIn, l_1stWon, l_2ndWon, l_SvGms, l_bpSaved, l_bpFaced) VALUES
    (2024580, 1, 'A004', 8, 'Andy Murray', 12, 2480, 'A006', NULL, 'Sam Taylor', 87, 750, '6-4 6-3 7-6(5)', 5, 'R16', 142, 6, 4, 104, 61, 46, 19, 16, 0, 1, 2, 1, 89, 54, 35, 16, 16, 3, 6),
    (2024580, 2, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A004', 8, 'Andy Murray', 12, 2480, '6-3 6-2 6-4', 5, 'QF', 118, 10, 4, 79, 53, 34, 12, 14, 0, 3, 5, 3, 87, 48, 34, 17, 13, 1, 4),
    (2024580, 3, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A003', 3, 'Roger Federer', 3, 5690, '7-6(4) 6-4 6-3', 5, 'SF', 165, 6, 0, 94, 54, 39, 20, 16, 0, 1, 13, 2, 91, 50, 35, 24, 16, 6, 8),
    (2024580, 4, 'A002', 2, 'Rafael Nadal', 2, 7260, 'A001', 1, 'Novak Djokovic', 1, 11000, '6-7(3) 6-4 3-6 7-5 6-4', 5, 'F', 291, 12, 1, 186, 128, 97, 31, 27, 1, 3, 5, 4, 153, 97, 77, 30, 27, 7, 11),
    (2024540, 1, 'A003', 2, 'Roger Federer', 3, 5690, 'A004', 6, 'Andy Murray', 10, 2760, '6-4 6-4 6-2', 5, 'QF', 124, 15, 3, 79, 45, 35, 17, 14, 1, 5, 6, 4, 95, 53, 35, 23, 14, 5, 5),
    (2024540, 2, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A002', 3, 'Rafael Nadal', 2, 7260, '6-3 3-6 7-6(2) 6-4', 5, 'SF', 210, 12, 5, 147, 101, 67, 21, 21, 3, 4, 15, 5, 114, 63, 46, 30, 20, 3, 4),
    (2024540, 3, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A003', 2, 'Roger Federer', 3, 5690, '7-6(5) 6-1 7-6(4)', 5, 'F', 170, 2, 3, 112, 61, 48, 28, 17, 2, 2, 7, 3, 89, 54, 39, 17, 16, 3, 3),
    (2025404, 1, 'A006', NULL, 'Sam Taylor', 64, 910, 'A002', 2, 'Rafael Nadal', 2, 7260, '7-5 6-7(6) 6-4', 3, 'R32', 178, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL),
    (2025404, 2, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A003', 3, 'Roger Federer', 4, 4790, '6-4 6-4', 3, 'SF', 95, 15, 1, 57, 34, 26, 13, 10, 2, 4, 4, 1, 68, 42, 32, 14, 10, 3, 5),
    (2025404, 3, 'A001', 1, 'Novak Djokovic', 1, 11000, 'A006', NULL, 'Sam Taylor', 64, 910, '6-2 6-1', 3, 'F', 61, 8, 4, 45, 27, 18, 9, 8, 0, 1, 9, 2, 42, 26, 19, 7, 7, 1, 1),
    -- Walkover: never played, so it must not count in head-to-heads or recent matches.
    (2025404, 4, 'A003', 3, 'Roger Federer', 4, 4790, 'A001', 1, 'Novak Djokovic', 1, 11000, 'W/O', 3, 'QF', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL),
    (2025520, 1, 'A002', 2, 'Rafael Nadal', 2, 7260, 'A004', 9, 'Andy Murray', 14, 2260, '6-1 6-2 6-3', 5, 'QF', 112, 14, 5, 78, 46, 30, 18, 12, 6, 6, 11, 3, 80, 53, 40, 15, 12, 0, 0),
    (2025520, 2, 'A002', 2, 'Rafael Nadal', 2, 7260, 'A003', 4, 'Roger Federer', 4, 4790, '6-3 6-4 6-2', 5, 'SF', 131, 2, 2, 78, 47, 31, 15, 14, 2, 7, 6, 4, 72, 41, 26, 15, 13, 0, 4),
    (2025520, 3, 'A002', 2, 'Rafael Nadal', 2, 7260, 'A001', 1, 'Novak Djokovic', 1, 11000, '6-4 6-3 2-6 7-5', 5, 'F', 224, 5, 2, 110, 62, 44, 27, 20, 2, 2, 8, 3, 125, 87, 59, 18, 19, 7, 7);

INSERT INTO WTAMatches (tourney_id, match_num, wid, wseed, wname, wrank, wrank_points, lid, lseed, lname, lrank, lrank_points, score, best_of, round, minutes, w_ace, w_df, w_svpt, w_1stIn, w_1stWon, w_2ndWon, w_SvGms, w_bpSaved, w_bpFaced, l_ace, l_df, l_svpt, l_1stIn, l_1stWon, l_2ndWon, l_SvGms, l_bpSaved, l_bpFaced) VALUES
    (2024580, 1, 'W001', 1, 'Serena Williams', 1, 11000, 'W004', 5, 'Simona Halep', 6, 3750, '6-3 6-4', 3, 'QF', 84, 12, 2, 64, 36, 24, 13, 10, 2, 5, 3, 5, 63, 37, 24, 13, 9, 2, 4),
    (2024580, 2, 'W001', 1, 'Serena Williams', 1, 11000, 'W002', 4, 'Venus Williams', 5, 4190, '6-4 7-5', 3, 'SF', 96, 15, 1, 60, 38, 25, 11, 11, 2, 4, 13, 1, 72, 44, 33, 14, 11, 1, 4),
    (2024580, 3, 'W003', 2, 'Maria Sharapova', 2, 7260, 'W006', NULL, 'Sam Taylor', 71, 850, '6-1 6-2', 3, 'SF', 58, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL),
    (2024580, 4, 'W003', 2, 'Maria Sharapova', 2, 7260, 'W001', 1, 'Serena Williams', 1, 11000, '4-6 6-3 6-4', 3, 'F', 142, 1, 0, 100, 62, 44, 22, 15, 5, 5, 13, 5, 88, 61, 44, 13, 14, 3, 5),
    (2024540, 1, 'W002', 3, 'Venus Williams', 4, 4790, 'W003', 2, 'Maria Sharapova', 2, 7260, '7-6(3) 6-4', 3, 'SF', 101, 8, 1, 79, 52, 34, 14, 12, 0, 0, 13, 5, 71, 43, 34, 12, 11, 2, 3),
    (2024540, 2, 'W001', 1, 'Serena Williams', 1, 11000, 'W002', 3, 'Venus Williams', 4, 4790, '6-2 6-4', 3, 'F', 79, 7, 5, 51, 29, 22, 11, 9, 1, 3, 12, 1, 58, 33, 25, 14, 9, 0, 3),
    (2025520, 1, 'W004', 3, 'Simona Halep', 3, 5690, 'W001', 1, 'Serena Williams', 1, 11000, '6-4 3-6 6-3', 3, 'SF', 131, 10, 4, 84, 49, 31, 17, 14, 2, 7, 13, 5, 98, 64, 44, 16, 14, 0, 0),
    (2025520, 2, 'W004', 3, 'Simona Halep', 3, 5690, 'W003', 2, 'Maria Sharapova', 2, 7260, '6-2 6-3', 3, 'F', 77, 5, 1, 52, 30, 23, 11, 9, 0, 1, 14, 1, 51, 31, 23, 10, 8, 3, 4),
    -- Walkover, lowercase as it sometimes appears in the source data.
    (2025520, 3, 'W002', 4, 'Venus Williams', 4, 4790, 'W001', 1, 'Serena Williams', 1, 11000, 'w/o', 3, 'QF', NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL),
    (2025808, 1, 'W001', 1, 'Serena Williams', 1, 11000, 'W003', 3, 'Maria Sharapova', 3, 5690, '6-3 6-3', 3, 'RR', 74, 9, 1, 50, 33, 26, 9, 9, 1, 4, 3, 3, 49, 33, 23, 7, 9, 0, 1),
    (2025808, 2, 'W001', 1, 'Serena Williams', 1, 11000, 'W004', 2, 'Simona Halep', 2, 7260, '7-5 6-4', 3, 'F', 98, 4, 1, 63, 35, 26, 16, 11, 0, 0, 13, 0, 69, 38, 25, 18, 11, 0, 4);

INSERT INTO Rankings (pid, rank, points, date) VALUES
    ('A001', 1, 11055, '2025-01-06'),
    ('A002', 2, 9230, '2025-01-06'),
    ('A003', 3, 7600, '2025-01-06'),
    ('A004', 4, 4120, '2025-01-06'),
    ('A005', 5, 3900, '2025-01-06'),
    ('A010', 6, 3450, '2025-01-06'),
    ('A008', 7, 3100, '2025-01-06'),
    ('A002', 1, 10480, '2025-11-10'),
    ('A001', 2, 10150, '2025-11-10'),
    ('A005', 3, 6200, '2025-11-10'),
    ('A003', 4, 5300, '2025-11-10'),
    ('A006', 5, 3010, '2025-11-10'),
    ('A007', 6, 2850, '2025-11-10'),
    ('A009', 7, 2400, '2025-11-10'),
    ('A008', 8, 2100, '2025-11-10'),
    ('A010', 9, 1950, '2025-11-10');

INSERT INTO TableCounts (table_name, row_count) VALUES
    ('ATPMatches', 13),
    ('WTAMatches', 10),
    ('Tournaments', 8),
    ('Players', 16),
    ('Rankings', 16),
    ('Metadata', 1);
