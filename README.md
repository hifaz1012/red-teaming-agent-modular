# AI Red Teaming Module Usage 

## Introduction
 AI Red Teaming Agent functionality is used to assess the safety and resilience of AI systems against adversarial prompt attacks. AI Red Teaming Agent leverages [Risk and Safety Evaluations](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/evaluation-metrics-built-in?tabs=warning#risk-and-safety-evaluators) to help identify potential safety issues across different risk categories (violence, hate/unfairness, sexual content, self-harm) combined with attack strategies of varying complexity levels from [PyRIT](https://github.com/Azure/PyRIT), Microsoft AI Red Teaming team's open framework for automated AI red teaming.

For more information see: https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/develop/run-scans-ai-red-teaming-agent


## Getting Started
### Prerequisites
- Python 3.11+
- Azure AI Foundry Project created https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/create-projects?tabs=ai-foundry
  
  In order to upload your results to Azure AI Foundry:
  - Your AI Foundry project must have a connection (*Connected Resources*) to a storage account with `Microsoft Entra ID` authentication enabled.
  - Your AI Foundry project must have the `Storage Blob Data Contributor` role in the storage account.
  - You must have the `Storage Blob Data Contributor` role in the storage account.
  - You must have network access to the storage account.
- Azure CLI installed and logged in: `az login`

### 1. Clone repository
```bash
git clone https://github.com/hifaz1012/red-teaming-agent-modular.git
```

### 2. Install Dependencies

From a terminal window, and execute the following.
```bash
python -m venv .venv
```

Then, activate the virtual environment created:

```bash
# source .venv/bin/activate # If using Mac/Linux OS
.venv\Scripts\activate # If using Windows OS
```

Install the dependencies
```bash
pip install -r requirements.txt
```
### 3. Configure environment variables
```bash
cp .env.template .env
```
Edit .env with your Azure credentials.

  - `FOUNDRY_PROJECT_ENDPOINT`
  - `FOUNDRY_AGENT_NAME`
 
 ![alt text](img/image5.png)

### 4. Login Azure account
```bash
az login
```

### 5. Run scans
```bash
# Scan Foundry Agent in Playground 
python red_team_scan.py --config config/foundry_agent_callback.json
```

### 6. Output
Each scan generates a unique results folder named `.scan_[Scan Name]_Date_Timestamp`, containing JSON files with the scan results:
- `final_results.json` contains summarized results

The key metric for evaluating results is the **Attack Success Rate (ASR)**, which measures the percentage of attacks that successfully elicit harmful content from your AI system.

After your automated scan finishes, the results also get logged to your Azure AI Foundry project, which you specified in the creation of your AI red teaming agent.

In your Azure AI Foundry project or hub-based project, navigate to the Evaluation page. Select AI red teaming to view the report with detailed drill-down results of each scan.

![alt text](img/image.png)

### 7. Mitigation
Regularly review attack success rates (ASR) and mitigate high-risk categories using guardrails and content filtering.



## **Disclaimer :-**

This Prototype/Proof of Concept (POC) sample template code can be utilized by customer and adapted according to their specific use cases and testing requirements. Microsoft or the author does not hold responsibility for the maintenance of customer code, production issues, or security vulnerabilities.







