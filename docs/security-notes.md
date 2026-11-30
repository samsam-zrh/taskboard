# Security notes

| Question | Answer |
| --- | --- |
| What data do we store? | Task IDs, titles, descriptions and statuses. Everything stays in memory. |
| Who should be able to change a task? | Its owner, once authentication is added. Right now there are no accounts. |
| What inputs come from the user? | The task fields in the JSON body and the ID in the URL. |
| What can go wrong? | Someone can change another person's tasks, or fill the memory by creating too many tasks. |
| What secrets could appear later? | The database password, signing key and CI tokens. |
| What protections are in place? | Input validation with tests, local secrets ignored by Git, and pull requests with review on main. |
| What should we automate next? | Run the tests on every pull request and block the merge if they fail. |

We added .gitignore before the first commit so local settings and keys would not enter Git history.
