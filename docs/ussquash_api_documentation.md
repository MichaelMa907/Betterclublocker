# Unofficial `api.ussquash.com` Documentation (Reverse-Engineered)

> **Status:** Community reverse-engineering notes from this repository and local endpoint probing.
> 
> **Important:** This is **not** official vendor documentation.

## 1) What this document is

This document describes what can be confirmed from this codebase and what appears likely but unverified.

- **Confirmed** means used directly in repository code paths.
- **Observed-in-data** means fields/endpoints implied by stored datasets.
- **Candidate** means plausible endpoint patterns tested or inferred, but not confirmed as stable.

## 2) Base host

- `https://api.ussquash.com/resources`

## 3) Confirmed endpoints (used by this repo)

### 3.1 List tournaments

**GET** `/tournaments`

Example used by app:

```text
/resources/tournaments?TopRecords=500&ngbId=10142&OrganizerType=1&Sanctioned=1&Status=1
/resources/tournaments?TopRecords=500&ngbId=10142&OrganizerType=1&Sanctioned=1&Status=3
```

#### Known query params

- `TopRecords` (int): max rows to return
- `ngbId` (int): governing organization scope (repo uses `10142`)
- `OrganizerType` (int): organizer filter (repo uses `1`)
- `Sanctioned` (int/bool-like): sanctioned filter (repo uses `1`)
- `Status` (int): tournament state (`1` scheduled, `3` results in this app)

#### Typical response shape (object array)

Common fields seen in repository dataset:

- IDs and names: `TournamentID`, `TournamentName`, `VenueId`, `VenueName`
- Date fields: `StartDate`, `EndDate`, `Entry_Open`, `Entry_Close`, `CreateDate`, `UpdateDate`
- Metrics: `NumPlayers`, `PlayersOnDraw`, `NumMatches`
- Classification: `EventType`, `EventTypeCode`, `SeasonID`, `StartingTimesID`

### 3.2 List tournament match matrix by date

**GET** `/res/trn/live_matrix`

Example used by app:

```text
/resources/res/trn/live_matrix?date=2022-12-15&tournamentId=12345
```

#### Known query params

- `date` (YYYY-MM-DD)
- `tournamentId` (int)

#### Typical response shape (object array)

Match-level fields observed in stored data and preprocessing logic:

- Keys: `matchid`, `MatchDate`, `StartTime`, `CourtNumber`, `Title`
- Players: `hPlayerName`, `vPlayerName`, optional partner fields
- Result fields: `Winner`, `Score_Short`, `wset1..wset5`, `oset1..oset5`
- Timing fields: `gameDuration1..gameDuration5`, `matchStart`, `matchEnd`
- Classification: `RoundDescr`, `SectionDescr`, `SinglesDoubles`, `Matchstatus`, `sportId`

### 3.3 Rankings pages

**GET** `/rankings/9/current`

Example used by app:

```text
/resources/rankings/9/current?divisions=2&pageNumber=1
/resources/rankings/9/current?divisions=1&pageNumber=1
```

#### Known query params

- `divisions` (int): app uses `2` and `1`
- `pageNumber` (int): app iterates pages until empty response

#### Typical response shape (object array)

Observed ranking fields include:

- Rank and grouping: `ranking`, `season`, `division`, `type`
- Identity: `firstName`, `lastName`, `playerId`, `gender`, `dob`, `age`
- Performance: `rating`, `averagedPoints`, `totalPoints`
- Profile/contact-ish: `profilePictureUrl`, `email`, `homeClub`, `city`, `state`, `location`

## 4) Authentication model (from observed behavior)

The implemented repository calls endpoints with plain `GET` requests and no explicit:

- API key
- bearer token
- cookie injection
- CSRF token
- login/session bootstrap

So at least these paths appear callable without explicit app-side auth in this codebase.

## 5) Data pipeline used by this app

1. Fetch tournaments (scheduled + results).
2. For each tournament, iterate each date from `StartDate` to `EndDate`.
3. Request `live_matrix` per date + tournament.
4. Append and deduplicate by `matchid`.
5. Fetch rankings pages until empty page.
6. Persist all results as local `data/*.pkl` files.

## 6) Candidate endpoint map (hypothesis / best-effort probing)

The following patterns are plausible and worth testing in your own environment. They are **not guaranteed**.

### 6.1 Player profile/history style candidates

- `/users/{id}`
- `/user/{id}`
- `/players/{id}`
- `/player/{id}`
- `/res/player/{id}`
- `/res/player/matches?playerId={id}`
- `/matches?playerId={id}`
- `/matches?ussquashId={id}`

### 6.2 Tournament-related candidates

- `/tournaments/{id}`
- `/res/trn/draw?tournamentId={id}`
- `/res/trn/matches?tournamentId={id}`
- `/res/trn/results?tournamentId={id}`

### 6.3 Rankings variations

- `/rankings/{orgId}/current?...`
- `/rankings/{orgId}/history?...`

> These are naming-pattern guesses based on common sports API conventions and existing endpoint structure.

## 7) Common implementation gotchas

- **Date format mismatch:** tournament payloads may contain `MM-DD-YYYY`; `live_matrix` expects `YYYY-MM-DD`.
- **Scope mismatch:** `ngbId` greatly changes coverage.
- **Coverage mismatch:** this app intentionally covers tournament data, not all match types.
- **Schema drift:** missing keys can break strict dataframe column assumptions.

## 8) Reliability / fragility notes

Because this is unofficial and reverse-engineered:

- endpoint paths can change
- query params can be reinterpreted
- payload keys may be added/removed without versioning
- historical backfills may appear/disappear

## 9) Suggested validation checklist

When adopting any endpoint, validate:

1. HTTP status and content-type.
2. Empty-body vs empty-array handling.
3. Key presence for dates and IDs.
4. Date parsing and timezone handling.
5. Pagination stop condition (`[]` in rankings path).
6. Deduping key (`matchid` fallback strategy).

## 10) Legal + privacy caution

Treat personally identifying fields (e.g., email) carefully and avoid collecting/storing beyond legitimate use.

