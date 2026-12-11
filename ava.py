import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime, timedelta
import json
import os
import calendar

st.set_page_config(page_title="Ava – GreenGuard", layout="wide")

if "assistant_name" not in st.session_state:
    st.session_state.assistant_name = "Ava"

DATA_FILE = "clients.json"
EXPENSES_FILE = "expenses.json"
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f: json.dump([], f)
if not os.path.exists(EXPENSES_FILE):
    with open(EXPENSES_FILE, "w") as f: json.dump([], f)

def load_clients():
    with open(DATA_FILE, "r") as f: return json.load(f)
def save_clients(clients):
    with open(DATA_FILE, "w") as f: json.dump(clients, f, indent=2)
def load_expenses():
    with open(EXPENSES_FILE, "r") as f: return json.load(f)
def save_expenses(e):
    with open(EXPENSES_FILE, "w") as f: json.dump(e, f, indent=2)

components.html("""
<div id="clock" style="font-size:28px; font-weight:bold; font-family:monospace; color:#00ff9d; text-align:center; padding:10px;"></div>
<script>
function updateClock() {
    const now = new Date();
    const dateStr = now.toLocaleDateString('en-GB', { weekday:'long', year:'numeric', month:'long', day:'numeric' });
    const timeStr = now.toLocaleTimeString('en-GB', { hour12:false });
    document.getElementById('clock').innerHTML = dateStr + ' &nbsp;|&nbsp; ' + timeStr;
}
updateClock();
setInterval(updateClock, 1000);
</script>
""", height=70)

st.title(f"{st.session_state.assistant_name} – GreenGuard Lawn Care")
st.caption("Keystone Holdings Ltd · We Cut. We Clear. We Leave. · Prices in BZD ($)")

with st.sidebar:
    st.header("Assistant Settings")
    new_name = st.text_input("Assistant name", value=st.session_state.assistant_name)
    if st.button("Update name"):
        st.session_state.assistant_name = new_name
        st.rerun()

FREQ_OPTIONS = ["Every 2 weeks", "Every 3 weeks", "Every 4 weeks", "Custom"]

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Pricing & Quotes", "Clients", "Calendar", "Photos", "Business"])

with tab1:
    st.subheader("Pricing Calculator")
    client_name = st.text_input("Client name")
    whatsapp = st.text_input("WhatsApp number")
    address = st.text_input("Property address")
    notes = st.text_area("Notes / hazards / instructions")

    col1, col2, col3 = st.columns(3)
    with col1:
        base = st.number_input("Base rate ($ per visit)", value=40.0, step=5.0)
        lot_type = st.selectbox("Property type", ["Lot with house", "Empty lot"])
        lot_adjust = 0.0 if lot_type == "Lot with house" else st.number_input("Empty lot adjustment ($)", value=10.0, step=5.0)
    with col2:
        extra_trim = st.number_input("Extra trimming ($)", value=0.0, step=5.0)
        notes_adjust = st.number_input("Notes / hazards / debris ($)", value=0.0, step=5.0)
        grave = st.checkbox("Include grave cleaning")
        if grave:
            grave_fee = st.number_input("Grave cleaning ($ per visit)", value=15.0, step=5.0)
            grave_freq = st.selectbox("Grave frequency", FREQ_OPTIONS)
            if grave_freq == "Custom":
                st.text_input("Custom grave frequency")
            grave_disc = st.slider("Grave job discount (%)", 0, 30, 0)
        else:
            grave_fee = grave_disc = 0
            grave_freq = "Every 4 weeks"
    with col3:
        term = st.selectbox("Contract length", ["6 months", "12 months"])
        num_properties = st.number_input("Number of properties", min_value=1, max_value=6, value=1)
        term_disc = st.slider("Contract length discount (%)", 0, 20, 10 if term == "12 months" else 0)
        prop_disc = st.slider("Multi-property discount (%)", 0, 25, 12 if num_properties > 1 else 0)

    st.subheader("Per Property")
    my_freq = st.selectbox("Your lawn frequency", FREQ_OPTIONS)
    if my_freq == "Custom":
        st.text_input("Custom lawn frequency")
    caretaker_price = st.number_input("Caretaker $ per visit", 0.0, step=5.0)
    caretaker_freq = st.selectbox("Caretaker frequency", FREQ_OPTIONS + ["Unknown"])

    visits_map = {"Every 2 weeks": 13, "Every 3 weeks": 9, "Every 4 weeks": 7, "Custom": 8}
    lawn_rate = base + lot_adjust + extra_trim + notes_adjust
    my_visits = visits_map.get(my_freq, 0) * (2 if term == "12 months" else 1) if lawn_rate > 0 else 0
    grave_visits = visits_map.get(grave_freq, 0) * (2 if term == "12 months" else 1) if grave and grave_fee > 0 else 0

    lawn_discounted = lawn_rate * my_visits * (1 - term_disc/100) * (1 - prop_disc/100)
    grave_discounted = (grave_fee * grave_visits * (1 - grave_disc/100)) if grave else 0
    combined = lawn_discounted + grave_discounted

    if caretaker_price > 0 and caretaker_freq not in ["Unknown", "Custom"]:
        c_visits = visits_map.get(caretaker_freq, 0) * (2 if term == "12 months" else 1)
        caretaker_total = caretaker_price * c_visits
        savings = caretaker_total - lawn_discounted
    else:
        caretaker_total = savings = 0

    st.divider()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Lawn discounted", f"${lawn_discounted:,.0f}")
    c2.metric("Grave discounted", f"${grave_discounted:,.0f}" if grave else "—")
    c3.metric("Combined total", f"${combined:,.0f}")
    c4.metric("Caretaker total", f"${caretaker_total:,.0f}" if caretaker_total else "—")
    c5.metric("Savings vs caretaker", f"${savings:,.0f}" if savings > 0 else "—")

    st.subheader("Full Price Breakdown")
    if base > 0:
        st.write(f"• Base lawn care: ${base:,.2f}")
    if lot_adjust > 0:
        st.write(f"• Empty lot adjustment: ${lot_adjust:,.2f}")
    if extra_trim > 0:
        st.write(f"• Extra trimming: ${extra_trim:,.2f}")
    if notes_adjust > 0:
        st.write(f"• Notes / hazards / debris: ${notes_adjust:,.2f}")
    st.write(f"**Lawn subtotal per visit: ${lawn_rate:,.2f}**")
    st.write(f"**Number of lawn visits: {my_visits}**")
    st.write(f"**Lawn total after discounts: ${lawn_discounted:,.2f}**")
    if grave:
        st.write(f"• Grave cleaning: ${grave_fee:,.2f} per visit")
        st.write(f"**Grave visits: {grave_visits}**")
        st.write(f"**Grave total after discount: ${grave_discounted:,.2f}**")
    else:
        st.write("**Grave visits: 0**")
    st.write(f"**Combined total: ${combined:,.2f}**")

    col_q, col_s = st.columns(2)
    with col_q:
        if st.button("Create Quotation"):
            quote = f"Client: {client_name}\nCombined: ${combined:,.2f}\nFrequency: {my_freq}"
            st.code(quote)
            st.download_button("Download", quote, "Quote.txt")
    with col_s:
        if st.button("Save Contract", type="primary") and client_name:
            clients = load_clients()
            end = datetime.now() + timedelta(days=180 if "6" in term else 365)
            clients.append({
                "name": client_name,
                "whatsapp": whatsapp,
                "address": address,
                "notes": notes,
                "type": "Contract",
                "combined": combined,
                "frequency": my_freq,
                "term": term,
                "end": end.strftime("%Y-%m-%d"),
                "service_date": "",
                "status": "Pending",
                "paid": False,
                "paid_amount": 0,
                "photos": [],
                "job_notes": ""
            })
            save_clients(clients)
            st.success("Contract saved")

with tab2:
    st.subheader("Clients")
    clients = load_clients()
    search = st.text_input("Search")
    for i, c in enumerate(clients):
        if c.get("type") != "Contract":
            continue
        if search and search.lower() not in c.get("name","").lower():
            continue
        with st.expander(f"{c.get('name')} — ${c.get('combined',0):,.0f} · {c.get('status','Pending')}"):
            st.write("WhatsApp:", c.get("whatsapp"))
            st.write("Address:", c.get("address"))
            st.write("Scheduled date:", c.get("service_date") or "Not set yet")
            st.write("Notes:", c.get("notes"))
            st.write("Frequency:", c.get("frequency"))
            st.write("Ends:", c.get("end"))
            st.write("Status:", c.get("status", "Pending"))

            if st.button("Mark Completed", key=f"comp_{i}"):
                c["status"] = "Done"
                save_clients(clients)
                st.rerun()

            paid = st.checkbox("Payment received", value=c.get("paid", False), key=f"paid_{i}")
            amt = st.number_input("Amount paid ($)", value=float(c.get("paid_amount", 0)), key=f"amt_{i}")
            if st.button("Update payment", key=f"upay_{i}"):
                c["paid"] = paid
                c["paid_amount"] = amt
                if paid:
                    c["status"] = "Paid"
                save_clients(clients)
                st.rerun()

            if st.button("WhatsApp: Job confirmed", key=f"wa1_{i}"):
                st.code(f"Hi {c['name']}, your lawn care is confirmed for {c.get('service_date','soon')}. - GreenGuard")
            if st.button("WhatsApp: On the way", key=f"wa2_{i}"):
                st.code(f"Hi {c['name']}, on the way to your property now. - GreenGuard")
            if st.button("WhatsApp: Job done", key=f"wa3_{i}"):
                st.code(f"Hi {c['name']}, job completed. Thank you. - GreenGuard")

            jn = st.text_area("Job notes after visit", value=c.get("job_notes",""), key=f"jn_{i}")
            if st.button("Save job notes", key=f"sjn_{i}"):
                c["job_notes"] = jn
                save_clients(clients)

            if st.button("Delete", key=f"del_{i}"):
                clients.pop(i)
                save_clients(clients)
                st.rerun()

with tab3:
    st.subheader("Calendar — Set Exact Service Dates")
    clients = load_clients()
    contract_clients = [c for c in clients if c.get("type") == "Contract"]
    if contract_clients:
        selected = st.selectbox("Select client", [c["name"] for c in contract_clients])
        exact_date = st.date_input("Exact service date")
        if st.button("Set / Update Date"):
            for c in clients:
                if c.get("name") == selected:
                    c["service_date"] = str(exact_date)
                    save_clients(clients)
                    st.success("Date set")
                    break
    st.write("**Scheduled this month**")
    for c in contract_clients:
        if c.get("service_date"):
            st.write(f"{c['name']} — {c['service_date']} ({c.get('status','Pending')})")

with tab4:
    st.subheader("Photos")
    clients = load_clients()
    if clients:
        sel = st.selectbox("Client", [c.get("name") for c in clients if c.get("type")=="Contract"])
        up = st.file_uploader("Add photo", type=["png","jpg","jpeg"])
        if up and st.button("Attach photo"):
            for c in clients:
                if c.get("name") == sel:
                    c.setdefault("photos", []).append(up.name)
                    save_clients(clients)
                    st.success("Attached")

with tab5:
    st.subheader("Business Overview")
    clients = load_clients()
    contracts = [c for c in clients if c.get("type")=="Contract"]
    st.metric("Active contracts", len(contracts))
    paid_total = sum(c.get("paid_amount", 0) for c in contracts)
    st.metric("Total received", f"${paid_total:,.0f}")

    st.subheader("Expenses")
    desc = st.text_input("Expense description")
    amt = st.number_input("Amount", 0.0)
    if st.button("Add expense") and desc:
        exps = load_expenses()
        exps.append({"date": datetime.now().strftime("%Y-%m-%d"), "desc": desc, "amount": amt})
        save_expenses(exps)
        st.success("Added")
    for e in load_expenses():
        st.write(f"{e['date']} — {e['desc']} — ${e['amount']:,.2f}")

st.caption("GreenGuard Lawn Care · Keystone Holdings Ltd")
