# FastAPI Boilerplate

## Hoppscotch collections

Keep the API's requests in Hoppscotch, through the `hoppscotch` MCP server.

- The project's collection is not defined yet. Before the first write, ask the user which collection to use or what to name a new one, then record the name here.
- When you add an endpoint, create a matching request in that collection. When you change or remove one, update or delete its request.
- Group requests in one child collection per controller, named after its route prefix (for example, `things` for `/things`).
- List the existing requests first, so you do not create duplicates.
- Use `http://127.0.0.1:8000` as the base URL, and include an example body for requests that need one.
- Never store real credentials or tokens in a request.
- Do not touch any other collection in the account.
- `execute_request` cannot reach localhost. Verify endpoints with `pytest` or `curl` instead.
- If the MCP server is unavailable, say so and list the requests that still need to be created.
