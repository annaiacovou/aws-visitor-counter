# AWS Serverless Visitor Counter

A beginner AWS project: a web page that shows how many times it has been visited.
Each visit calls an **AWS Lambda** function, which adds 1 to a number stored in
**Amazon DynamoDB** and returns the new count.

```
Browser (GitHub Pages)  ──►  Lambda function URL  ──►  Lambda (Python)  ──►  DynamoDB table
        ◄────────────────────── {"visits": 42} ◄──────────────────────────────────┘
```

**AWS services used:** Lambda, DynamoDB, IAM
**Cost:** $0 at this scale (see [Staying free](#staying-free))

---

## What I learned

- Creating and securing an AWS account (MFA, IAM users, budget alerts)
- Writing a serverless function in Python with `boto3`
- Storing data in a NoSQL database (DynamoDB) with atomic counters
- Least-privilege IAM permissions
- Calling an API from a web page and handling CORS

---

## Step 0: Set up your AWS account safely

1. Sign up at <https://aws.amazon.com/free/> and pick the **Free plan** when asked.
   It can't charge you unless you upgrade. Check the page for the current terms.
2. **Turn on MFA for the root user:** account name (top right) → *Security credentials* →
   *Assign MFA device*. Use an authenticator app.
3. **Create a budget alert:** search *Budgets* → *Create budget* → *Zero spend budget*
   → enter your email.
4. *(Recommended)* Create an IAM user for daily work in *IAM* → *Users* and sign in
   as that user instead of root.
5. Pick one **region** (top right, e.g. `us-east-1`) and use it for every step.

## Step 1: Create the DynamoDB table

1. Open **DynamoDB** → *Create table*.
2. Table name: `visitor-count`
3. Partition key: `id` (type **String**)
4. Leave the defaults and click *Create table*.

You don't need to add any items. The Lambda function creates the first one.

## Step 2: Create the Lambda function

1. Open **Lambda** → *Create function* → *Author from scratch*.
2. Name: `visitor-counter`, Runtime: the latest **Python 3.x**.
3. Click *Create function*.
4. In the *Code* tab, replace the contents of `lambda_function.py` with
   [`lambda/lambda_function.py`](lambda/lambda_function.py) and click **Deploy**.
5. In *Configuration* → *Environment variables*, add `TABLE_NAME` = `visitor-count`.

## Step 3: Give the function permission to use the table

Lambda functions can't access anything by default. You have to grant access.

1. In the function, go to *Configuration* → *Permissions* and click the **role name**.
   It opens in IAM.
2. *Add permissions* → *Create inline policy* → *JSON*.
3. Paste [`iam/lambda-dynamodb-policy.json`](iam/lambda-dynamodb-policy.json), replacing
   `REGION` (e.g. `us-east-1`) and `ACCOUNT_ID` (the 12-digit number in the top-right menu).
4. Name it `visitor-count-update` and save.

This lets the function do exactly one thing: update that one table. Granting only what's
needed is called **least privilege**.

## Step 4: Give the function a public URL

1. In the function, go to *Configuration* → *Function URL* → *Create function URL*.
2. Auth type: **NONE** (a public counter has to be callable by anyone).
3. Expand *Additional settings*, tick **Configure CORS**, and set:
   - Allow origin: `*` (later, tighten it to `https://annaiacovou.github.io`)
   - Allow methods: `GET`
4. Save, then open the URL in your browser. You should see `{"visits": 1}`.
   Refresh it and the number goes up.

## Step 5: Show it on a web page

1. Open [`docs/index.html`](docs/index.html) and replace
   `PASTE_YOUR_FUNCTION_URL_HERE` with your function URL.
2. Open the file in your browser to test it.
3. To publish it, push this repo to GitHub, then go to *Settings* → *Pages* and set the
   source to the `main` branch and the `/docs` folder. Your page will be at
   `https://annaiacovou.github.io/aws-visitor-counter/`.

---

## Staying free

| Service  | Why it's free here |
|----------|--------------------|
| Lambda   | Always-free tier: 1 million requests per month |
| DynamoDB | Always-free tier: 25 GB storage and enough capacity for a small app |
| Hosting  | GitHub Pages, not AWS |

- **Never commit AWS access keys.** This repo's `.gitignore` blocks common credential files,
  but always check `git status` before committing.
- Avoid EC2, NAT Gateways, RDS, load balancers and SageMaker while learning.
  They're the usual cause of surprise bills.

## Cleaning up

When you're done, take screenshots for this README, then delete in this order: the
**function URL**, the **Lambda function**, its **IAM role** (IAM → Roles →
`visitor-counter-role-…`), and the **DynamoDB table**.

## Next steps

- Define everything as code with **AWS SAM** or **Terraform** instead of clicking in the console
- Deploy automatically from GitHub with **GitHub Actions** using OIDC (no stored keys)
- Count unique visitors instead of page loads
