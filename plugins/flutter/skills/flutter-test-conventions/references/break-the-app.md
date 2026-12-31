# Break the app to test the test

The surest way to know whether a test has value. Work in a **temporary copy**, never in the open working tree, so that broken app code cannot be committed by accident.

```bash
git worktree add --detach <temp-dir> <commit>
cd <temp-dir> && flutter pub get   # then the project's code generation, if any
# 1. run the test: it must pass
# 2. change exactly one place in the app code
# 3. run again: it must FAIL, at the related check
# 4. restore the change; when finished: git worktree remove <temp-dir>
```

| The test name says | What to break |
|---|---|
| Debounces, merges fast actions | Set the delay to 0 |
| Has a limit (length, count) | Remove the limit check |
| Sends nothing, shows nothing | Make the app really send or show it, also one second late |
| Sends the right content | Change one field of the request body |
| Shows an error when the server refuses | Swallow the error and treat it as success |
| Blocks a double tap | Remove the guard flag |
| Shows the full content, not cut | Add `maxLines` to the text widget |
| Shows a chart, card or image | Replace the drawing with an empty box |
| Right place, right order | Swap two blocks |

Tests that are not committed yet are missing from the new worktree: copy them there, or copy the whole project folder (without `build/`) instead of using `git worktree`.

If the test stays green, it violates AT-04, provided the break is really visible: temporarily add a correct check and see that one fail. A compile error does not count as a failure; try again.
