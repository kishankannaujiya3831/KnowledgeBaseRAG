import streamlit as st

def clear_chat_history():
    st.session_state.messages = [{"role": "assistant", "content": "Feel free to question me about networks?"}]
    # st.session_state.show_feedback_form = False
    # st.session_state.show_feedback_button = False

# Define the mapping of document names to schemas
document_schema_mapping = {
    # "All Documents": "all_docs",
    "23501-j10": "gpp_doc1",
    "24229-j00": "gpp_doc2",
    "26114-i80": "gpp_doc3",
    "5G Mobility and Traffic Management Guideline": "guide_doc1",
    "5G Voice SA RAN Solution Guideline": "guide_doc2",
    "alarms_defination": "def_doc3",
    "counter_chunk_processed": "def_doc2",
    "E2E MMTEL Voice RCA - Technical Guideline.docx": "guide_doc3",
    "NDO - VoNR and EPSFB Tuning and Optimization Guideline - RevC2": "guide_doc4",
    "NRPMEvents": "def_doc4",
    "NR Traffic Steering Solution Guideline":  "guide_doc5",
    "parameter_chunk_processed": "def_doc1"
}

def setup_sidebar3():
    """Setup the sidebar with all configuration options"""
    # Add a dropdown in the sidebar for document selection
    # selected_document = st.sidebar.selectbox(
    #     f"**Select Document**",
    #     options=list(document_schema_mapping.keys()),
    #     format_func=lambda doc: f"{doc}"
    # )

    # # Get the corresponding schema for the selected option
    # selected_schema = document_schema_mapping[selected_document]
    # search_method = "densevector_search"
    # if document_schema_mapping[selected_document] == "all_docs":
    #     search_method = "densevector_multi_doc_search"

    # Get the re-ranking status
    reranker = True
    # reranker = st.sidebar.checkbox("Apply Re-Ranker Model", value=True)

    # Technology Filter with multiselect optons
    technology_filter = ["5G", "LTE", "NR", "NR SA"]
    technology_filter = sorted(technology_filter)
    st.session_state.technology_filter = st.sidebar.multiselect(
        "Technology",
        options=technology_filter,
        default=["5G", ]
    )

    # Application Filter with multiselect optons
    application_filter = ["Not Applicable", "MBB", "FWA", "Voice", "IoT", "Differentiated Connectiviy", "Private Networks"]
    application_filter = sorted(application_filter)
    st.session_state.application_filter = st.sidebar.multiselect(
        "Application",
        options=application_filter,
        default=["Not Applicable", ]
    )

    # Acitivity Filter with multiselect optons
    activity_filter = [
        "Not Applicable", 
        "Audit",
        "Tuning",
        "Design",
        "Planning",
        "Optimisation",
        "Technology Introduction",
        "Capacity and Dimensioning"
    ]
    activity_filter = sorted(activity_filter)
    st.session_state.activity_filter = st.sidebar.multiselect(
        "Activity",
        options=activity_filter,
        default=["Not Applicable", ]
    )

    # Document Class Filter with multiselect optons
    doc_class_filter = [
        "Reference", 
        "Product Description",
        "Guideline",
        "Standardization"
    ]
    doc_class_filter = sorted(doc_class_filter)
    st.session_state.doc_class_filter = st.sidebar.multiselect(
        "Document Class",
        options=doc_class_filter,
        default=["Guideline", ]
    )

    st.sidebar.markdown("---")

    # st.sidebar.button('Clear Chat History', on_click=clear_chat_history)

    # return selected_document, selected_schema, search_method, reranker
    return reranker


def setup_sidebar():
    # Initialize session state if not already set
    if "filter_mode" not in st.session_state:
        st.session_state.filter_mode = None
    if "selected_document" not in st.session_state:
        st.session_state.selected_document = []
    if "selected_schema" not in st.session_state:
        st.session_state.selected_schema = ""
    if "technology_filter" not in st.session_state:
        st.session_state.technology_filter = []
    if "application_filter" not in st.session_state:
        st.session_state.application_filter = []
    if "activity_filter" not in st.session_state:
        st.session_state.activity_filter = []
    if "doc_class_filter" not in st.session_state:
        st.session_state.doc_class_filter = []

    # Two buttons to select the filtering mode (side-by-side)
    col1, col2 = st.sidebar.columns([4, 6])
    if col1.button("Tagging", key="btn_tagging", use_container_width=True):
        st.session_state.filter_mode = "tags"
    if col2.button("Document Selection", key="btn_document", use_container_width=True):
        st.session_state.filter_mode = "document"

    # Show options based on the selected filtering mode
    if st.session_state.filter_mode == "tags":
        # st.sidebar.markdown("### Tagging Options")
        # Clear document selection
        st.session_state.selected_document = []
        st.session_state.selected_schema = ""
        
        technology_filter = ["5G", "LTE", "NR", "NR SA"]
        application_filter = [
            "Not Applicable", "MBB", "FWA", "Voice", "IoT",
            "Differentiated Connectivity", "Private Networks"
        ]
        activity_filter = [
            "Not Applicable", "Audit", "Tuning", "Design", "Planning",
            "Optimisation", "Technology Introduction", "Capacity and Dimensioning"
        ]
        doc_class_filter = ["Reference", "Product Description", "Guideline", "Standardization"]
        
        st.session_state.technology_filter = st.sidebar.multiselect(
            "Technology", options=sorted(technology_filter), default=["5G"]
        )
        st.session_state.application_filter = st.sidebar.multiselect(
            "Application", options=sorted(application_filter), default=["Not Applicable"]
        )
        st.session_state.activity_filter = st.sidebar.multiselect(
            "Activity", options=sorted(activity_filter), default=["Not Applicable"]
        )
        st.session_state.doc_class_filter = st.sidebar.multiselect(
            "Document Class", options=sorted(doc_class_filter), default=["Guideline"]
        )
        
    elif st.session_state.filter_mode == "document":
        # st.sidebar.markdown("### Document Selection")
        # Clear tags options
        st.session_state.technology_filter = []
        st.session_state.application_filter = []
        st.session_state.activity_filter = []
        st.session_state.doc_class_filter = []
        
        # Define the mapping of document names to schemas
        document_schema_mapping = {
            # "All Documents": "all_docs",
            "23501-j10": "gpp_doc1",
            "24229-j00": "gpp_doc2",
            "26114-i80": "gpp_doc3",
            "5G Mobility and Traffic Management Guideline": "guide_doc1",
            "5G Voice SA RAN Solution Guideline": "guide_doc2",
            "alarms_defination": "def_doc3",
            "counter_chunk_processed": "def_doc2",
            "E2E MMTEL Voice RCA - Technical Guideline.docx": "guide_doc3",
            "NDO - VoNR and EPSFB Tuning and Optimization Guideline - RevC2": "guide_doc4",
            "NRPMEvents": "def_doc4",
            "NR Traffic Steering Solution Guideline":  "guide_doc5",
            "parameter_chunk_processed": "def_doc1"
        }

        selected_documents = st.sidebar.multiselect(
            "Select Document", options=list(document_schema_mapping.keys())
        )
        st.session_state.selected_document = selected_documents
        st.session_state.selected_schema = [
            document_schema_mapping.get(doc, "") for doc in selected_documents
        ]
        
    else:
        st.sidebar.info("Please select a filtering mode using the buttons above.")
