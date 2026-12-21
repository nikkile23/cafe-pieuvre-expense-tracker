import streamlit as st
import requests

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json"
}


# -------------------------
# MEMBERS
# -------------------------

Members = ["Nikki Le", "Quan Vu", "Quan Nguyen"]


# -------------------------
# EVENT INFORMATION
# Expenses are now stored in Supabase
# -------------------------

EVENTS = {
    "Greenville Pop Up": {
        "date": "9/20/2026",
        "revenue": 646
    },

    "Augusta Pop Up": {
        "date": "10/02/2026",
        "revenue": 477.5
    },

    "Ageless Pop Up": {
        "date": "10/23/2026",
        "revenue": 329
    },

    "Augusta Pt.2": {
        "date": "11/08/2026",
        "revenue": 369.75
    },

    "Thrift Street Pt. 2": {
        "date": "11/14/2026",
        "revenue": 860.91
    },
    
    "Foward City Church": {
        "date": "12/1/2026",
        "revenue": 265
    },

    "Pretty in Vintage": {
        "date": "12/5/2026",
        "revenue": 444.51
    },
    
    "Pretty in Vintage Pt. 2": {
            "date": "12/19/2026",
            "revenue": 67
        },

    "Augusta Pt. 3": {
            "date": "1/16/2027",
            "revenue": 0
        }
}


# -------------------------
# SUPABASE FUNCTIONS
# -------------------------
def load_expenses(event_name):

    response = requests.get(
        f"{SUPABASE_URL}/rest/v1/expenses",
        headers=HEADERS,
        params={
            "select": "*",
            "event": f"eq.{event_name}",
            "order": "id.asc"
        }
    )

    response.raise_for_status()

    expenses = response.json()

    for expense in expenses:
        expense["cost"] = float(expense["cost"])

    return expenses


def add_expense(event_name, item, cost, paid_by):

    response = requests.post(
        f"{SUPABASE_URL}/rest/v1/expenses",
        headers={
            **HEADERS,
            "Prefer": "return=minimal"
        },
        json={
            "event": event_name,
            "item": item,
            "cost": float(cost),
            "paid_by": paid_by
        }
    )

    response.raise_for_status()


def delete_expense(expense_id):

    response = requests.delete(
        f"{SUPABASE_URL}/rest/v1/expenses",
        headers=HEADERS,
        params={
            "id": f"eq.{expense_id}"
        }
    )

    response.raise_for_status()

# -------------------------
# PAGE TITLE
# -------------------------

st.image(
    "images/weedmatcha.png",
    use_container_width=True
)

st.title("Cafe Pieuvre")
st.caption("matcha matcha matcha")


# -------------------------
# EVENT PAGE FUNCTION
# -------------------------

def show_event(selected_event_name):

    event = EVENTS[selected_event_name]

    # Load current expenses directly from Supabase
    event_expenses = load_expenses(selected_event_name)

    st.header(selected_event_name)
    st.write("Event Date:", event["date"])


    # -------------------------
    # CALCULATE TOTAL EXPENSES
    # -------------------------

    total_expenses = 0

    for expense in event_expenses:
        total_expenses += expense["cost"]


    # -------------------------
    # CALCULATE PROFIT
    # -------------------------

    profit = event["revenue"] - total_expenses


    # -------------------------
    # CALCULATE AMOUNT PAID
    # -------------------------

    amount_paid = {}

    for person in Members:
        amount_paid[person] = 0

    for expense in event_expenses:

        person = expense["paid_by"]
        cost = expense["cost"]

        if person in amount_paid:
            amount_paid[person] += cost


    # -------------------------
    # PROFIT PER PERSON
    # -------------------------

    profit_per_person = profit / len(Members)


    # -------------------------
    # GENERAL SUMMARY
    # -------------------------

    st.subheader("General Summary")

    col1, col2, col3, col4, = st.columns(4)

    col1.metric(
        "Revenue",
        f"${event['revenue']:.2f}"
    )

    col2.metric(
        "Expenses",
        f"${total_expenses:.2f}"
    )

    col3.metric(
        "Net Profit",
        f"${profit:.2f}"
    )

    col4.metric(
        "Profit Per Person",
        f"${profit_per_person:.2f}"
    )


    # -------------------------
    # MEMBER SUMMARY
    # -------------------------

    st.subheader("Member Summary")

    for person in Members:

        st.write(
            f"**{person}** — Paid ${amount_paid[person]:.2f}"
        )


    # -------------------------
    # VIEW PAYOUT
    # -------------------------

    st.subheader("View Your Payout")

    person_name = st.text_input(
        "Enter your name:",
        key=f"name_{selected_event_name}"
    ).strip().lower()

    if person_name:

        member_found = False

        for person in Members:

            if person.lower() == person_name:

                member_found = True

                reimbursement = amount_paid[person]

                final_payout = (
                    reimbursement
                    + profit_per_person
                )

                st.write(
                    f"### Payout for {person}"
                )

                st.write(
                    f"Reimbursement: **${reimbursement:.2f}**"
                )

                st.write(
                    f"Profit Share: **${profit_per_person:.2f}**"
                )

                st.write(
                    f"Total Payout: **${final_payout:.2f}**"
                )

                break

        if member_found == False:

            st.error(
                "Member not found."
            )


    # -------------------------
    # ADD AN EXPENSE
    # -------------------------

    st.subheader("Add an Expense")

    with st.form(
        f"expense_form_{selected_event_name}",
        clear_on_submit=True
    ):

        paid_by = st.selectbox(
            "Who paid?",
            Members,
            key=f"paid_by_{selected_event_name}"
        )

        item = st.text_input(
            "What was the expense?",
            key=f"item_{selected_event_name}"
        )

        cost = st.number_input(
            "How much did it cost?",
            min_value=0.00,
            step=0.01,
            format="%.2f",
            key=f"cost_{selected_event_name}"
        )

        submit = st.form_submit_button(
            "Add Expense"
        )

        if submit:

            if item.strip() == "":

                st.error(
                    "Please enter what the expense was."
                )

            elif cost <= 0:

                st.error(
                    "Please enter a cost greater than $0."
                )

            else:

                try:

                    add_expense(
                        selected_event_name,
                        item.strip(),
                        cost,
                        paid_by
                    )

                    st.success(
                        f"Added: {item.strip()}"
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        f"Could not add expense: {e}"
                    )


    # -------------------------
    # EXPENSE LIST
    # -------------------------

    st.subheader("Expense List")

    if len(event_expenses) > 0:

        # Don't display the database ID or event name
        display_expenses = []

        for expense in event_expenses:

            display_expenses.append({
                "Item": expense["item"],
                "Cost": expense["cost"],
                "Paid By": expense["paid_by"]
            })

        st.dataframe(
            display_expenses,
            use_container_width=True,
            hide_index=True
        )


        # -------------------------
        # DELETE AN EXPENSE
        # -------------------------

        st.subheader("Delete an Expense")

        expense_options = []

        for i, expense in enumerate(event_expenses):

            expense_options.append(
                f"{i + 1}. {expense['item']} - "
                f"${expense['cost']:.2f} - "
                f"Paid by {expense['paid_by']}"
            )

        expense_to_delete = st.selectbox(
            "Select the expense you want to delete:",
            expense_options,
            key=f"delete_expense_{selected_event_name}"
        )

        if st.button(
            "Delete Expense",
            key=f"delete_button_{selected_event_name}"
        ):

            index_to_delete = expense_options.index(
                expense_to_delete
            )

            deleted_expense = event_expenses[
                index_to_delete
            ]

            try:

                delete_expense(
                    deleted_expense["id"]
                )

                st.success(
                    f"Deleted: {deleted_expense['item']}"
                )

                st.rerun()

            except Exception as e:

                st.error(
                    f"Could not delete expense: {e}"
                )

    else:

        st.write(
            "No expenses have been added yet."
        )


# -------------------------
# EVENT TABS
# -------------------------

home_tab, greenville_tab, augusta_tab, ageless_tab, augusta2_tab, thriftstreet_tab, fowardcitychurch_tab, prettyintinvintage_tab, prettyinvintage2_tab, augusta3_tab = st.tabs(
    [
        "🏠 Home",
        "Greenville",
        "Augusta",
        "Ageless",
        "Augusta Pt. 2",
        "Thrift Street Pt. 2",
        "Foward City Church",
        "Pretty in Vintage",
        "Pretty in Vintage Pt. 2",
        "Augusta Pt. 3"
    ]
)


# -------------------------
# HOME PAGE
# -------------------------

# -------------------------
# HOME PAGE
# -------------------------

with home_tab:

    st.header(
        "Track expenses, revenue, profits, and payouts for each Cafe Pieuvre pop-up."
    )

    st.divider()

    col1, col2, col3, col4, col5, col6, col7, col8, col9 = st.columns(9)

    with col1:
        st.write("**Greenville**")
        st.write("📅 September 20, 2026")
        st.write("Completed")

    with col2:
        st.write("**Augusta**")
        st.write("📅 October 2, 2026")
        st.write("Completed")

    with col3:
        st.write("**Ageless**")
        st.write("📅 October 23, 2026")
        st.write("Completed")

    with col4:
            st.write("**Augusta 2.0**")
            st.write("📅 November 8, 2026")
            st.write("Completed")

    with col5:
        st.write("**Thrift Street 2.0**")
        st.write("📅 November 14, 2026")
        st.write("Completed")

    with col6:
        st.write("**Foward City Church**")
        st.write("📅 December 1, 2026")
        st.write("Completed")

    with col7:
        st.write("**Pretty in Vintage**")
        st.write("📅 December 5, 2026")
        st.write("Completed")

    with col8:
        st.write("**Pretty in Vintage Pt. 2**")
        st.write("📅 December 19, 2026")
        st.write("Upcoming")

    with col9:
        st.write("**Augusta 3.0**")
        st.write("📅 TBD")
        st.write("Upcoming")


# -------------------------
# GREENVILLE
# -------------------------

with greenville_tab:
    show_event("Greenville Pop Up")


# -------------------------
# AUGUSTA
# -------------------------

with augusta_tab:
    show_event("Augusta Pop Up")

# -------------------------
# AGELESS
# -------------------------

with ageless_tab:
    show_event("Ageless Pop Up")

# -------------------------
# Augusta 2.0
# -------------------------

with augusta2_tab:
    show_event("Augusta Pt.2")


# -------------------------
# THRIFT STREET
# -------------------------

with thriftstreet_tab:
    show_event("Thrift Street Pt. 2")

# -------------------------
# Foward City Church
# -------------------------

with fowardcitychurch_tab:
    show_event("Foward City Church")


# -------------------------
# PRETTY IN VINTAGE
# -------------------------

with prettyintinvintage_tab:
    show_event("Pretty in Vintage")
    

# -------------------------
# Pretty in Vintage Pt. 2
# -------------------------
with prettyinvintage2_tab:
    show_event("Pretty in Vintage Pt. 2")

# -------------------------
# AUGUSTA 3.0
# -------------------------
with augusta3_tab:
    show_event("Augusta Pt. 3")


