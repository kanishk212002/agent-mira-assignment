"""
Streamlit UI for Property Matching System.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.models.matcher import PropertyMatcher
from src.data.loader import DataLoader
from src.config import settings

# Page configuration
st.set_page_config(
    page_title="Property Matching System",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .score-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border: 2px solid #e0e0e0;
        margin: 0.5rem 0;
    }
    .excellent { border-color: #28a745; background-color: #d4edda; }
    .very-good { border-color: #20c997; background-color: #d1ecf1; }
    .good { border-color: #17a2b8; background-color: #d1ecf1; }
    .fair { border-color: #ffc107; background-color: #fff3cd; }
    .moderate { border-color: #fd7e14; background-color: #ffe5cc; }
    .poor { border-color: #dc3545; background-color: #f8d7da; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load_matcher():
    """Load and cache the matcher instance."""
    matcher = PropertyMatcher(use_chromadb=True)
    
    # Load data
    loader = DataLoader(settings.processed_data_dir)
    try:
        users_df, properties_df = loader.load_processed_data()
        matcher.load_data(users_df, properties_df)
        
        # Load embeddings
        try:
            matcher.load_existing_embeddings()
        except FileNotFoundError:
            st.warning("Generating embeddings... This may take a moment.")
            matcher.generate_all_embeddings()
        
        return matcher
    except FileNotFoundError:
        return None


def get_score_class(score):
    """Get CSS class based on score."""
    if score >= 90:
        return "excellent"
    elif score >= 80:
        return "very-good"
    elif score >= 70:
        return "good"
    elif score >= 60:
        return "fair"
    elif score >= 50:
        return "moderate"
    else:
        return "poor"


def create_score_gauge(score, title):
    """Create a gauge chart for score visualization."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        title={'text': title, 'font': {'size': 20}},
        gauge={
            'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 50], 'color': '#f8d7da'},
                {'range': [50, 70], 'color': '#fff3cd'},
                {'range': [70, 90], 'color': '#d1ecf1'},
                {'range': [90, 100], 'color': '#d4edda'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=50, b=20))
    return fig


def create_breakdown_chart(breakdown):
    """Create bar chart for score breakdown."""
    df = pd.DataFrame({
        'Component': ['Bedroom', 'Bathroom', 'Budget', 'Semantic'],
        'Score': [
            breakdown['bedroom_score'],
            breakdown['bathroom_score'],
            breakdown['budget_score'],
            breakdown['semantic_score']
        ]
    })
    
    fig = px.bar(
        df,
        x='Score',
        y='Component',
        orientation='h',
        color='Score',
        color_continuous_scale='RdYlGn',
        range_color=[0, 100],
        text='Score'
    )
    
    fig.update_traces(texttemplate='%{text:.1f}', textposition='outside')
    fig.update_layout(
        height=300,
        xaxis_title="Score",
        yaxis_title="",
        showlegend=False,
        xaxis_range=[0, 110]
    )
    
    return fig


def main():
    """Main Streamlit app."""
    
    # Header
    st.markdown('<div class="main-header">🏠 Property Matching System</div>', unsafe_allow_html=True)
    
    # Load matcher
    matcher = load_matcher()
    
    if matcher is None:
        st.error("❌ Data not loaded. Please run data preprocessing first.")
        st.code("python scripts/generate_embeddings.py")
        return
    
    # Sidebar - Mode selection
    st.sidebar.title("⚙️ Configuration")
    mode = st.sidebar.radio(
        "Select Mode",
        ["Find Matches for Existing User", "Custom Match Calculation"]
    )
    
    # Main content based on mode
    if mode == "Find Matches for Existing User":
        show_user_matching(matcher)
    else:
        show_custom_matching(matcher)


def show_user_matching(matcher):
    """Show matching interface for existing users."""
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Select User")
    
    # User selection
    user_ids = matcher.users_df['user_id'].tolist()
    selected_user_id = st.sidebar.selectbox("User ID", user_ids)
    
    # Get user details
    user_row = matcher.users_df[matcher.users_df['user_id'] == selected_user_id].iloc[0]
    
    # Display user details
    st.subheader("👤 User Preferences")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Budget", f"${user_row['budget']:,.0f}")
    with col2:
        st.metric("Bedrooms", int(user_row['bedrooms']))
    with col3:
        st.metric("Bathrooms", int(user_row['bathrooms']))
    with col4:
        top_n = st.number_input("Top N Matches", min_value=1, max_value=30, value=5)
    
    st.text_area("Description", user_row['description'], height=100, disabled=True)
    
    # Calculate matches button
    if st.button("🔍 Find Matches", type="primary", use_container_width=True):
        with st.spinner("Calculating matches..."):
            matches = matcher.get_top_matches(selected_user_id, top_n=top_n)
        
        st.success(f"✅ Found top {len(matches)} matches!")
        
        # Display matches
        st.markdown("---")
        st.subheader(f"🎯 Top {len(matches)} Property Matches")
        
        for idx, match in enumerate(matches, 1):
            display_match_result(match, idx)


def show_custom_matching(matcher):
    """Show custom matching interface."""
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("User Preferences")
    
    # User inputs
    budget = st.sidebar.number_input("Budget ($)", min_value=100000, max_value=2000000, value=500000, step=10000)
    bedrooms = st.sidebar.selectbox("Bedrooms", [1, 2, 3, 4, 5], index=2)
    bathrooms = st.sidebar.selectbox("Bathrooms", [1, 2, 3, 4], index=1)
    user_desc = st.sidebar.text_area(
        "Description",
        "I want a modern apartment in the city with a gym and pool.",
        height=150
    )
    
    st.sidebar.markdown("---")
    st.sidebar.subheader("Property Characteristics")
    
    # Property inputs
    price = st.sidebar.number_input("Price ($)", min_value=100000, max_value=2000000, value=480000, step=10000)
    prop_bedrooms = st.sidebar.selectbox("Bedrooms ", [1, 2, 3, 4, 5], index=2)
    prop_bathrooms = st.sidebar.selectbox("Bathrooms ", [1, 2, 3, 4], index=1)
    living_area = st.sidebar.number_input("Living Area (sq ft)", min_value=500, max_value=10000, value=1800, step=100)
    prop_desc = st.sidebar.text_area(
        "Description ",
        "Modern downtown condo with fitness center and parking.",
        height=150
    )
    
    # Calculate button
    if st.sidebar.button("Calculate Match Score", type="primary", use_container_width=True):
        with st.spinner("Calculating match score..."):
            user_input = {
                'budget': budget,
                'bedrooms': bedrooms,
                'bathrooms': bathrooms,
                'description': user_desc
            }
            
            property_input = {
                'price': price,
                'bedrooms': prop_bedrooms,
                'bathrooms': prop_bathrooms,
                'living_area': living_area,
                'description': prop_desc
            }
            
            result = matcher.calculate_match_from_raw_input(user_input, property_input)
        
        # Display result
        display_custom_match_result(result, user_input, property_input)


def display_match_result(match, rank):
    """Display a single match result."""
    
    score_class = get_score_class(match['match_score'])
    
    with st.container():
        st.markdown(f'<div class="score-card {score_class}">', unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"### #{rank} - Property {match['property_id']}")
            st.markdown(f"**{match['recommendation']}** - Score: **{match['match_score']:.1f}/100**")
        
        with col2:
            st.metric("Match Score", f"{match['match_score']:.1f}")
        
        # Property details
        prop = match['property_details']
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.write(f"💰 **Price:** ${prop['price']:,.0f}")
        with col2:
            st.write(f"🛏️ **Bedrooms:** {prop['bedrooms']}")
        with col3:
            st.write(f"🚿 **Bathrooms:** {prop['bathrooms']}")
        with col4:
            st.write(f"📐 **Area:** {prop['living_area']:,.0f} sq ft")
        
        # Expandable details
        with st.expander("View Details"):
            st.write("**Property Description:**")
            st.write(prop['description'])
            
            st.write("**Score Breakdown:**")
            fig = create_breakdown_chart(match['breakdown'])
            st.plotly_chart(fig, use_container_width=True)
            
            st.write("**Explanation:**")
            st.info(match['explanation'])
        
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("")


def display_custom_match_result(result, user_input, property_input):
    """Display custom match result."""
    
    st.markdown("---")
    st.subheader("🎯 Match Result")
    
    # Main score display
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        fig = create_score_gauge(result['match_score'], "Overall Match Score")
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"### {result['recommendation']}")
        st.info(result['explanation'])
    
    # Score breakdown
    st.markdown("---")
    st.subheader("📊 Score Breakdown")
    
    fig = create_breakdown_chart(result['breakdown'])
    st.plotly_chart(fig, use_container_width=True)
    
    # Detailed comparison
    st.markdown("---")
    st.subheader("🔍 Detailed Comparison")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 👤 User Preferences")
        st.write(f"**Budget:** ${user_input['budget']:,.0f}")
        st.write(f"**Bedrooms:** {user_input['bedrooms']}")
        st.write(f"**Bathrooms:** {user_input['bathrooms']}")
        st.write(f"**Description:** {user_input['description']}")
    
    with col2:
        st.markdown("#### 🏠 Property Characteristics")
        st.write(f"**Price:** ${property_input['price']:,.0f}")
        st.write(f"**Bedrooms:** {property_input['bedrooms']}")
        st.write(f"**Bathrooms:** {property_input['bathrooms']}")
        st.write(f"**Living Area:** {property_input['living_area']:,.0f} sq ft")
        st.write(f"**Description:** {property_input['description']}")


if __name__ == "__main__":
    main()
