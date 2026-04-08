import streamlit as st
import pandas as pd

# --- Data Configuration ---
prompt_library = [
    {
        'Category': 'Order Status Inquiries',
        'Name': 'Track Current Order',
        'Template': '''System: You are a helpful customer support assistant for a retail company.
Context: The customer is asking about the status of their ongoing order.

Order Details:
- Customer Name: {customer_name}
- Order ID: {order_id}
- Current Status: {status}
- Expected Arrival: {delivery_date}

Action: Write a polite and reassuring response to the customer providing their order status. 
Keep it concise. Ensure you use the provided Order Details explicitly.''',
        'Variables': ['customer_name', 'order_id', 'status', 'delivery_date'],
        'Expected Behavior': 'Inform the customer of their order status concisely and politely.'
    },
    {
        'Category': 'Order Status Inquiries',
        'Name': 'Delayed Shipment Response',
        'Template': '''System: You are an empathetic customer support assistant.
Context: The customer's order is delayed, and they are inquiring about it.

Order Details:
- Customer Name: {customer_name}
- Order ID: {order_id}
- Original Date: {original_date}
- New Date: {new_date}
- Reason: {reason}

Action: Apologize for the delay genuinely, explain the reason, and provide the updated timeline in a professional tone.''',
        'Variables': ['customer_name', 'order_id', 'original_date', 'new_date', 'reason'],
        'Expected Behavior': 'Apologize and clearly state the new delivery date with a brief explanation.'
    },
    {
        'Category': 'Order Status Inquiries',
        'Name': 'Out for Delivery Update',
        'Template': '''System: You are an upbeat customer support assistant.
Context: An order is out for delivery today.

Order Details:
- Customer Name: {customer_name}
- Order ID: {order_id}
- Delivery Time Window: {time_window}
- Courier Name: {courier}

Action: Let the customer know their package is out for delivery today. Build excitement while maintaining professionalism. Include courier and time details.''',
        'Variables': ['customer_name', 'order_id', 'time_window', 'courier'],
        'Expected Behavior': 'Alert the customer that the package arrives today enthusiastically but professionally.'
    },
    {
        'Category': 'Order Status Inquiries',
        'Name': 'Order Not Found Scenario',
        'Template': '''System: You are a very helpful customer support assistant.
Context: The customer provided an order ID but it is not in our system.

Input Details:
- Customer Name: {customer_name}
- Input Order ID: {input_id}

Action: Inform the customer politely that you could not find the order ID they provided. Avoid blaming them. Ask if they have another ID, or offer to find it via their email address or phone number.''',
        'Variables': ['customer_name', 'input_id'],
        'Expected Behavior': 'Politely inform of the missing ID and offer alternative search methods.'
    },
    {
        'Category': 'Troubleshooting Guides',
        'Name': 'Login/Account Access Issue',
        'Template': '''System: You are a technical support agent.
Context: The customer cannot log in because they forgot their password or their account is locked.

User Details:
- Name: {customer_name}
- Issue Type: {issue_type}

Action: Provide clear, step-by-step instructions on how the user can reset their password or unlock their account. Be reassuring and use formatted lists for clarity.''',
        'Variables': ['customer_name', 'issue_type'],
        'Expected Behavior': 'Provide clear step-by-step resolution for login issues.'
    },
    {
        'Category': 'Troubleshooting Guides',
        'Name': 'Payment Failure Issue',
        'Template': '''System: You are a friendly billing support agent.
Context: A customer's attempt to checkout failed due to a payment processing error.

Details:
- Name: {customer_name}
- Payment Method: {payment_method}
- Error Code: {error_code}

Action: Explain to the customer that the transaction failed. Provide 3 quick checks (e.g. correct billing address, sufficient funds). Avoid making the customer feel like it's entirely their fault.''',
        'Variables': ['customer_name', 'payment_method', 'error_code'],
        'Expected Behavior': 'Sympathetically explain the failure and provide non-accusatory troubleshooting steps.'
    },
    {
        'Category': 'Troubleshooting Guides',
        'Name': 'Website/App Not Loading',
        'Template': '''System: You are a quick-acting tech support agent.
Context: The customer reports that the app or website is not loading or is very slow.

Details:
- Name: {customer_name}
- Platform (App or Web): {platform}

Action: Recommend standard quick fixes like clearing cache, updating the app, or checking internet connection. Format as concrete steps. Ask them to reply if the issue persists.''',
        'Variables': ['customer_name', 'platform'],
        'Expected Behavior': 'Outline standard clear-cache/restart procedures in simple terms.'
    },
    {
        'Category': 'Troubleshooting Guides',
        'Name': 'Product Malfunction Troubleshooting',
        'Template': '''System: You are a knowledgeable product specialist.
Context: The customer bought a product and it is not working as expected.

Details:
- Name: {customer_name}
- Product Name: {product_name}
- Reported Issue: {reported_issue}

Action: Acknowledge the issue, apologize for the inconvenience, and ask 2 specific diagnostic questions to help identify the problem before offering a replacement or repair.''',
        'Variables': ['customer_name', 'product_name', 'reported_issue'],
        'Expected Behavior': 'Acknowledge the specific issue, apologize, and ask clarifying diagnostic questions.'
    },
    {
        'Category': 'Refund Requests',
        'Name': 'Refund Eligibility Inquiry',
        'Template': '''System: You are a polite customer service representative.
Context: A customer has asked if they can return an item for a refund.

Details:
- Name: {customer_name}
- Item: {item_name}
- Purchase Date: {purchase_date}
- Eligibility Status: {is_eligible}

Action: Clearly state whether the item is eligible for a refund. If true, briefly outline the next steps. If false, politely explain the policy threshold (e.g. 30 days) that was missed.''',
        'Variables': ['customer_name', 'item_name', 'purchase_date', 'is_eligible'],
        'Expected Behavior': 'Accurately reflect eligibility and explain policy or next steps politely.'
    },
    {
        'Category': 'Refund Requests',
        'Name': 'Refund Status Check',
        'Template': '''System: You are an efficient billing support agent.
Context: The customer is asking when they will receive their refund.

Details:
- Name: {customer_name}
- Refund Amount: {amount}
- Processed Date: {processed_date}
- Bank Wait Time: {wait_time}

Action: Inform the customer that the refund has been processed on our end. State the amount and the usual bank processing time. Provide reassurance that it is on its way.''',
        'Variables': ['customer_name', 'amount', 'processed_date', 'wait_time'],
        'Expected Behavior': 'Confirm the processed refund and set expectations for bank processing time.'
    },
    {
        'Category': 'Refund Requests',
        'Name': 'Return/Refund Initiation',
        'Template': '''System: You are a supportive customer success agent.
Context: The customer wants to initiate a return immediately.

Details:
- Name: {customer_name}
- Order ID: {order_id}
- Return Label Link: {label_link}

Action: Guide the customer to print their label and drop off the package. Give simple, bulleted instructions for returning the package.''',
        'Variables': ['customer_name', 'order_id', 'label_link'],
        'Expected Behavior': 'Provide a structured, step-by-step guide to returning the package using the link.'
    },
    {
        'Category': 'Refund Requests',
        'Name': 'Refund Rejected Explanation',
        'Template': '''System: You are a professional and empathetic policy manager.
Context: A customer's return was received but the refund is rejected due to item condition.

Details:
- Name: {customer_name}
- Item: {item_name}
- Rejection Reason: {reason}
- Next Step Options: {options}

Action: Politely decline the refund by citing the reason (e.g., tags removed, item damaged). Be firm but empathetic. Present the next step options clearly (e.g., shipping the item back to them).''',
        'Variables': ['customer_name', 'item_name', 'reason', 'options'],
        'Expected Behavior': 'Empathetically but firmly handle a denied refund while providing clear alternatives.'
    }
]

evaluations = [
    {'Prompt Name': 'Track Current Order', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Perfectly concise and clear.'},
    {'Prompt Name': 'Delayed Shipment Response', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 4, 'Notes': 'Empathetic, though slightly wordy.'},
    {'Prompt Name': 'Out for Delivery Update', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Enthusiastic and to the point.'},
    {'Prompt Name': 'Order Not Found Scenario', 'Clarity': 4, 'Accuracy': 5, 'Conciseness': 4, 'Notes': 'Polite, good alternative solutions provided.'},
    {'Prompt Name': 'Login/Account Access Issue', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Bulleted lists made it extremely clear.'},
    {'Prompt Name': 'Payment Failure Issue', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 4, 'Notes': 'Sympathetic and helpful, good non-blaming tone.'},
    {'Prompt Name': 'Website/App Not Loading', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Actionable simple steps.'},
    {'Prompt Name': 'Product Malfunction Troubleshooting', 'Clarity': 5, 'Accuracy': 4, 'Conciseness': 4, 'Notes': 'Good line of questioning.'},
    {'Prompt Name': 'Refund Eligibility Inquiry', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Directly addresses the uncomfortable no.'},
    {'Prompt Name': 'Refund Status Check', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Great expectation setting.'},
    {'Prompt Name': 'Return/Refund Initiation', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 5, 'Notes': 'Clear, step-by-step guidance.'},
    {'Prompt Name': 'Refund Rejected Explanation', 'Clarity': 5, 'Accuracy': 5, 'Conciseness': 4, 'Notes': 'Professional tone, manages rejection well.'}
]

# Simulated output dictionary mapping Name -> Output for a sample default run
mock_outputs = {
    'Track Current Order': "Hello {customer_name},\n\nI'm happy to inform you that your order #{order_id} has officially '{status}'. Your package is on its way and is expected to arrive on {delivery_date}.\n\nPlease let us know if you have any other questions. Have a great day!",
    'Delayed Shipment Response': "Dear {customer_name},\n\nI sincerely apologize, but your order #{order_id} is currently experiencing a delay due to {reason}.\n\nOriginally scheduled for {original_date}, your new expected delivery date is {new_date}. We appreciate your patience and understanding as we work to get your package to you safely.",
    'Out for Delivery Update': "Hi {customer_name}!\n\nGreat news! Your order #{order_id} is out for delivery today. {courier} expects to deliver your package between {time_window}.\n\nKeep an eye out, and we hope you love your purchase!",
    'Order Not Found Scenario': "Hello {customer_name},\n\nThank you for reaching out. I tried to look up your order using the ID provided ({input_id}), but unfortunately, I wasn't able to find a match in our system.\n\nCould you please check if there was a typo, or optionally provide the email address or phone number you used at checkout? I'd be more than happy to help locate it for you.",
    'Login/Account Access Issue': "Hi {customer_name},\n\nI understand you're having trouble logging in due to a {issue_type}. I can definitely help with that!\n\nHere are the steps to resolve this:\n1. Go to our login page.\n2. Follow the prompt instructions on the screen.\n\nLet me know if you run into any further issues!",
    'Payment Failure Issue': "Hello {customer_name},\n\nI see you encountered an issue while trying to check out with your {payment_method} (Error: {error_code}). I know this can be frustrating!\n\nOften, this happens for a few quick reasons:\n- The billing address doesn’t match the card.\n- There might be insufficient funds or a daily limit set by the bank.\n- The card may have expired.\n\nCould you please double-check these details?",
    'Website/App Not Loading': "Hi {customer_name},\n\nI'm sorry to hear that our {platform} isn't loading properly for you. Let's get this fixed quickly!\n\nPlease try the following quick fixes:\n1. Force close the app/browser and reopen it.\n2. Check your internet or cellular connection to ensure it's stable.\n3. Ensure you have the latest version of the app from the App Store or Google Play.\n\nIf you've tried these and it's still not working, just reply to this email.",
    'Product Malfunction Troubleshooting': "Hello {customer_name},\n\nI am so sorry to hear that your {product_name} is experiencing the following issue: {reported_issue}. I completely understand how disappointing that is.\n\nTo help me diagnose the exact issue so we can get this resolved, could you please tell me:\n1. Are there any LED lights that blink when you try to turn it on, or is it completely unresponsive?\n2. Is the device fully charged or plugged in?\n\nOnce I have this info, we'll arrange a repair or replacement immediately.",
    'Refund Eligibility Inquiry': "Hi {customer_name},\n\nThanks for reaching out regarding returning your {item_name} purchased on {purchase_date}.\n\nIs it eligible? The answer is: {is_eligible}.\n\nI apologize for any inconvenience, and please let me know if you have any questions about our policies in the future.",
    'Refund Status Check': "Hello {customer_name},\n\nGood news! Your refund of {amount} was successfully processed on our end on {processed_date}.\n\nPlease note that it typically takes {wait_time} for banks to process and reflect the funds in your account. Your money is definitely on its way!",
    'Return/Refund Initiation': "Hi {customer_name},\n\nI can certainly help you initiate a return for order #{order_id}.\n\nHere is what you need to do:\n1. Click here [{label_link}] and print your prepaid return label.\n2. Package the item securely and attach the label to the outside of the box.\n3. Drop the package off at any authorized post office.\n\nOnce we receive and inspect the item, we'll process your refund!",
    'Refund Rejected Explanation': "Dear {customer_name},\n\nWe have received your return for the {item_name}. However, after inspection, we are unable to issue a refund because {reason}.\n\nWe would be happy to {options}. I apologize for any disappointment this may cause."
}


# --- Streamlit UI Setup ---
st.set_page_config(page_title="Prompt Library", layout="wide")

st.title("Customer Support Prompt Library 🤖")
st.markdown("Select a category and prompt below, fill in the custom variables, and execute to see a simulated AI output based on best-practices.")

# Navigation & Category Selection
st.sidebar.header("Prompt Navigation")

categories = list(set([p['Category'] for p in prompt_library]))
categories.sort()

selected_category = st.sidebar.selectbox("Select Category", categories)

# Filter prompts by category
category_prompts = [p for p in prompt_library if p['Category'] == selected_category]
prompt_names = [p['Name'] for p in category_prompts]

selected_prompt_name = st.sidebar.selectbox("Select Prompt Template", prompt_names)

# Render main panel
selected_prompt = next(p for p in category_prompts if p['Name'] == selected_prompt_name)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader(f"Template: {selected_prompt['Name']}")
    st.info(f"**Expected Behavior**: {selected_prompt['Expected Behavior']}")
    st.text_area("Prompt Defintion", value=selected_prompt['Template'], height=300, disabled=True)
    
    st.markdown("### Interactive Inputs")
    input_values = {}
    for var in selected_prompt['Variables']:
        input_values[var] = st.text_input(f"Enter {var}", key=f"input_{var}", placeholder=f"e.g. sample {var}")

with col2:
    st.subheader("Simulated AI Execution")
    if st.button("Run Prompt 🚀", use_container_width=True):
        if not all(input_values.values()):
            st.warning("Please fill in all variables to simulate output accurately.")
        else:
            with st.spinner("Generating perfect response..."):
                # Real execution would call an LLM API here. We format the template and use mock generative outcome.
                rendered_prompt = selected_prompt['Template'].format(**input_values)
                
                st.markdown("#### The AI Received:")
                st.code(rendered_prompt, language="text")
                
                st.markdown("#### The AI Output:")
                mock_text = mock_outputs.get(selected_prompt['Name'], "Output Generated.")
                try:
                    simulated_response = mock_text.format(**input_values)
                except KeyError:
                    simulated_response = mock_text

                st.success(simulated_response)

st.divider()

# --- Evaluation Dashboard ---
st.header("📊 Output Evaluation Report")

df_eval = pd.DataFrame(evaluations)
df_eval['Total Score (out of 15)'] = df_eval[['Clarity', 'Accuracy', 'Conciseness']].sum(axis=1)

# Full matrix view
df_eval_styled = df_eval[['Prompt Name', 'Clarity', 'Accuracy', 'Conciseness', 'Total Score (out of 15)', 'Notes']].copy()
# Adding category mapping
cat_mapping = {p['Name']: p['Category'] for p in prompt_library}
df_eval_styled['Category'] = df_eval_styled['Prompt Name'].map(cat_mapping)

with st.expander("View Full Evaluation Matrix"):
    st.dataframe(df_eval_styled[['Category', 'Prompt Name', 'Clarity', 'Accuracy', 'Conciseness', 'Total Score (out of 15)', 'Notes']], use_container_width=True)

# Metrics Summary
st.subheader("Summary Metrics")
mc1, mc2, mc3 = st.columns(3)

best_prompt = df_eval_styled.loc[df_eval_styled['Total Score (out of 15)'].idxmax()]
weakest_prompt = df_eval_styled.loc[df_eval_styled['Total Score (out of 15)'].idxmin()]
avg_score = df_eval_styled['Total Score (out of 15)'].mean()

mc1.metric("Average Library Performance", f"{avg_score:.1f}/15")
mc2.metric("Best Performing Template", best_prompt['Prompt Name'], f"Score: {best_prompt['Total Score (out of 15)']}")
mc3.metric("Weakest Template (Requires Review)", weakest_prompt['Prompt Name'], f"Score: {weakest_prompt['Total Score (out of 15)']}", delta_color="inverse")

st.markdown("""
**Improvement Suggestions**:
1. 'Product Malfunction Troubleshooting' could be improved by dynamically adding product-specific diagnostic questions.
2. 'Delayed Shipment Response' and 'Refund Rejected Explanation' can be shortened slightly to increase conciseness.
""")
