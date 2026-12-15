# Bob ECHO-7 Static Site

This folder is a ready-to-deploy static landing page for Bob.

## Deploy (Netlify)
From this folder:
```bash
npx netlify-cli deploy --dir=. --prod
```
For the fixed site `https://gaggo-projects.netlify.app/`, Netlify auth and a linked site are required (`NETLIFY_AUTH_TOKEN` or `netlify login` + site link). Anonymous deploys create temporary URLs/password-protected drops.

## Deploy (GitHub Pages)
Publish the contents of this folder as a static site.