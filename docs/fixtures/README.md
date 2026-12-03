# Fixtures

`docs/fixtures/<module>/<function>.json` is an exact example of the return value
of `backend/explorer/services/<module>.py::<function>` (see `docs/CONTRACT.md`
section 3). The data tells one coherent story: day 17 of "Seul dans le Namib",
6:00 in the morning, 47 °C, a snake near the camp, a pack that is not ready.

Who uses them:
- **Service owners:** the skeleton services return these until the real DB
  code replaces them. The shape tests check that real outputs keep the same keys.
- **Screen authors:** inputs for terminal screen tests.
- **React:** mock data with `VITE_USE_MOCKS=1` (map in `frontend/src/app/mocks.js`).

If a shape changes, update `docs/CONTRACT.md` and these files in the same commit.
