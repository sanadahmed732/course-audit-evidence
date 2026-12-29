-- The full pattern: empties one table of the target, and copies all of the source. run.py runs it in one transaction.
TRUNCATE :target.:name;
INSERT INTO :target.:name SELECT * FROM :source.:name;
SELECT count(*) FROM :target.:name;
