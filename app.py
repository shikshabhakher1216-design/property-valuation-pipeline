import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

# Backend API configuration base URL
BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Real Estate Analytics Dashboard",
    page_icon="🏠",
    layout="wide"
)

st.title("🏠 Real Estate Property Valuation Dashboard")
st.markdown("---")

# Navigation Tabs Architecture
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "➕ Add Property", 
    "🔍 Search & Manage", 
    "🤖 ML Valuation Model", 
    "📜 Calculation Logs", 
    "📊 Analytics & Reports"
])

# =========================================================================
# TAB 1: ADD NEW PROPERTY DETAILS
# =========================================================================
with tab1:
    st.header("Register New Asset Record")
    
    with st.form("add_property_form"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            house_id = st.number_input("House ID (Unique Key)", min_value=1, step=1, value=1001)
            area_sqft = st.number_input("Total Area (Sqft)", min_value=100, step=50, value=1500)
            bedrooms = st.number_input("Bedrooms Count", min_value=1, max_value=10, value=3)
            bathrooms = st.number_input("Bathrooms Count", min_value=1, max_value=10, value=2)
            
        with col2:
            floors = st.number_input("Total Floors", min_value=1, max_value=5, value=1)
            age_years = st.number_input("Property Age (Years)", min_value=0, max_value=100, value=5)
            garage = st.selectbox("Garage Capacity", options=[0, 1, 2, 3])
            location = st.selectbox("Location Profile Type", options=["Rural", "Suburban", "Urban"])
            
        with col3:
            distance_city_km = st.number_input("Distance to City Center (km)", min_value=0.0, step=0.5, value=10.0)
            school_rating = st.slider("Local School Rating Index", min_value=1.0, max_value=10.0, value=7.5, step=0.1)
            crime_rate = st.selectbox("Neighborhood Crime Scale", options=[1, 2, 3], format_func=lambda x: ["Low", "Medium", "High"][x-1])
            actual_house_price = st.number_input("Market Value / Purchase Price ($)", min_value=1000.0, step=5000.0, value=350000.0)
            
        submit_btn = st.form_submit_button("Save Property to Database")
        
        if submit_btn:
            payload = {
                "house_id": house_id, "area_sqft": area_sqft, "bedrooms": bedrooms, "bathrooms": bathrooms,
                "floors": floors, "age_years": age_years, "garage": garage, "location": location,
                "distance_city_km": distance_city_km, "school_rating": school_rating, "crime_rate": crime_rate,
                "actual_house_price": actual_house_price
            }
            
            try:
                response = requests.post(f"{BASE_URL}/properties", json=payload)
                if response.status_code == 200:
                    st.success(f"🎉 Property record {house_id} successfully logged to central engine database.")
                else:
                    st.error(f"Execution Error ({response.status_code}): {response.json().get('detail')}")
            except Exception as e:
                st.error(f"Backend Server Connection Failed: {str(e)}")

# =========================================================================
# TAB 2: SEARCH & MANAGE PROPERTIES
# =========================================================================
with tab2:
    st.header("Inventory Lookup & Registry Controls")
    
    try:
        response = requests.get(f"{BASE_URL}/properties")
        if response.status_code == 200 and response.json():
            properties_df = pd.DataFrame(response.json())
            
            # Interactive search query filters
            search_query = st.text_input("Filter registry records by Location string text:", "")
            if search_query:
                filtered_df = properties_df[properties_df['location'].str.contains(search_query, case=False, na=False)]
            else:
                filtered_df = properties_df
                
            st.dataframe(filtered_df, use_container_width=True)
            
            # Record Delete Management Operation Control Pane
            st.markdown("---")
            st.subheader("⚠️ Registry Maintenance Panel")
            delete_id = st.number_input("Target House ID for immediate removal:", min_value=1, step=1)
            if st.button("Execute Record Deletion", type="primary"):
                del_resp = requests.delete(f"{BASE_URL}/properties/{delete_id}")
                if del_resp.status_code == 200:
                    st.success(f"Property profile {delete_id} successfully wiped from memory clusters.")
                    st.rerun()
                else:
                    st.error("Target property identifier index not located inside backend registry records.")
        else:
            st.info("No property records found. Please import dataset rows via the database ingestion loop.")
    except Exception as e:
        st.error(f"Backend Retrieval Pipeline Down: {str(e)}")

# =========================================================================
# TAB 3: MACHINE LEARNING PRICING PREDICTION MODEL
# =========================================================================
with tab3:
    st.header("Calculate Machine Learning Asset Valuation")
    st.markdown("Select a valid structural index ID below to pass parameters through the Phase 2 linear model.")
    
    target_predict_id = st.number_input("Enter Property Target House ID:", min_value=1, step=1, value=1)
    
    if st.button("Compute ML Pricing Prediction", type="secondary"):
        try:
            pred_resp = requests.post(f"{BASE_URL}/properties/{target_predict_id}/predict")
            if pred_resp.status_code == 200:
                data = pred_resp.json()
                st.balloons()
                
                # Highlight metrics cards display architecture
                st.markdown("### Evaluation Engine Outputs Summary")
                m1, m2, m3 = st.columns(3)
                m1.metric(label="Actual Registered Market Price", value=f"${data['actual_price']:,.2f}")
                m2.metric(label="ML Engine Evaluated Estimate Price", value=f"${data['predicted_price']:,.2f}")
                m3.metric(label="Residual Calculation Variance (Error)", value=f"${data['error']:,.2f}")
                
                st.success(f"Calculation Pipeline Status: {data['status']}")
            else:
                st.error("Evaluation crash: Target identifier value could not be resolved inside property tables.")
        except Exception as e:
            st.error(f"Calculation connection vector error aborted: {str(e)}")

# =========================================================================
# TAB 4: CALCULATION LOGS & AUDIT LOG HISTORY TRACKING
# =========================================================================
with tab4:
    st.header("Grandchild Prediction Ingestion History Logs")
    
    if st.button("Refresh Central Analytics Audit Logs"):
        st.rerun()
        
    try:
        history_resp = requests.get(f"{BASE_URL}/predictions/history")
        if history_resp.status_code == 200 and history_resp.json():
            history_df = pd.DataFrame(history_resp.json())
            st.dataframe(history_df.sort_values(by="history_id", ascending=False), use_container_width=True)
        else:
            st.info("System logging files empty. Run an execution sequence inside Tab 3 to register lines.")
    except Exception as e:
        st.error(f"Logging array connection vector error: {str(e)}")

# =========================================================================
# TAB 5: ANALYTICS SUMMARY STATISTICS & DOWNLOAD REPORTS
# =========================================================================
with tab5:
    st.header("System Statistics & Export Center")
    
    try:
        prop_resp = requests.get(f"{BASE_URL}/properties")
        hist_resp = requests.get(f"{BASE_URL}/predictions/history")
        
        if prop_resp.status_code == 200 and prop_resp.json():
            p_df = pd.DataFrame(prop_resp.json())
            
            # Section A: Key High Level Metric Aggregations
            st.subheader("Summary Metrics Summary")
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Asset Records In System", len(p_df))
            c2.metric("Average System Unit Area Space (Sqft)", f"{p_df['area_sqft'].mean():,.1f} sqft")
            c3.metric("Mean Actual Asset Value ($)", f"${p_df['actual_house_price'].mean():,.2f}")
            
            # Section B: Dynamic Visual Data Analytics Charts
            st.markdown("---")
            st.subheader("Data Distribution Data Graphics Charts")
            
            fig, ax = plt.subplots(1, 2, figsize=(14, 5))
            
            # Graph 1: Property Location Allocation Counts
            p_df['location'].value_counts().plot(kind='bar', ax=ax[0], color=['#4287f5', '#f542b3', '#42f569'])
            ax[0].set_title("Property Density Count By Location Profile Types")
            ax[0].set_ylabel("Count")
            ax[0].set_xlabel("Profile Region")
            
            # Graph 2: Structural Value Scales Density Layout Histogram
            ax[1].hist(p_df['actual_house_price'], bins=15, color='#9b42f5', edgecolor='black')
            ax[1].set_title("Market Value Distribution Density Spread")
            ax[1].set_xlabel("Value Bracket Price ($)")
            
            st.pyplot(fig)
            
            # Section C: Data File Export Configuration Utilities (Optional Task)
            st.markdown("---")
            st.subheader("📋 System Reporting Export Utility Center")
            
            if hist_resp.status_code == 200 and hist_resp.json():
                h_df = pd.DataFrame(hist_resp.json())
                
                # Compile unified master document file download button asset parameters
                csv_data = h_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Download System Prediction History Report (.CSV)",
                    data=csv_data,
                    file_name="Master_Valuation_Calculation_Report.csv",
                    mime="text/csv"
                )
            else:
                st.warning("Data tracking sheets are currently empty. Run an evaluation task to generate data arrays.")
    except Exception as e:
        st.error(f"Analytics aggregation parser error aborted: {str(e)}")