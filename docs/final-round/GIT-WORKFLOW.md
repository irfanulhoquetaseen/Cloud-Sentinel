# Team HECTORS final-round Git workflow

Clone Taseen's fork once. In this clone, `origin` points to the fork.

```sh
git clone https://github.com/irfanulhoquetaseen/Cloud-Sentinel.git
cd Cloud-Sentinel
git checkout final-dev
```

Start each feature from the latest integration branch. Replace `<name>/<feature>` with your branch name, such as `fojle/sdk-adapter`.

```sh
git checkout final-dev
git pull --ff-only origin final-dev
git checkout -b <name>/<feature>
```

Sync daily with a clean working tree. On a private, unpublished feature branch run `git fetch origin && git rebase origin/final-dev`. In Windows PowerShell 5.1, run the two commands on separate lines and continue only if the fetch succeeds. Once a branch is published, use `git fetch origin` followed by `git merge origin/final-dev` to bring it up to date. Never force-push shared branches.

Stage only the files your task needs. Review `git diff --cached` before committing. Never commit `.env` or credentials. Run `python -m pytest -q`, commit your changes, then publish and open a PR on the fork.

```sh
git push -u origin <name>/<feature>
gh pr create --repo irfanulhoquetaseen/Cloud-Sentinel --base final-dev --head <name>/<feature> --fill
```

Check the base before submitting. Team feature PRs always target the fork's `final-dev`. The fork's `main` serves the live demo. Wait for one approval and all required CI checks.

Between 7 and 14 December, Taseen opens the single final PR from the fork's `final-dev` to `abdullahalyf/Cloud-Sentinel:main` and uses **Create a merge commit** to preserve the team's commits and dates.
