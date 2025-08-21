import json
import os
import shutil
import pandas as pd
from pyvis.network import Network
from django.shortcuts import render, redirect
from django.conf import settings
from django.http import JsonResponse
from .forms import TroubleshooterForm
from .services import (
    get_teradata_engine,
    load_ontology_graph,
    get_all_failure_labels,
    get_metadata,
    get_partition_id,
    execute_troubleshooting_logic,
    get_root_cause_analysis
)
td_engine = get_teradata_engine()
conn = td_engine.connect()
sql_metadata = """sel * from PRD_RP_PRODUCT_VIEW.FNFM_FLEET_METADATA"""
df_metadata = pd.read_sql(sql_metadata, conn)
g = load_ontology_graph()
def troubleshooter_view(request):

    form = TroubleshooterForm()
    context = {
        'form': form,
        'messages': [],
        'failure_list': [],
    }

    if td_engine is None or g is None:
        context['messages'].append(
            "Error: Could not connect to data sources. Please check credentials and connection settings.")
        return render(request, 'troubleshooter.html', context)

    try:
        context['failure_list'] = get_all_failure_labels(g)

        if request.method == 'POST':
            selected_serial_number = request.POST.get('serial_number')
            selected_job_number = request.POST.get('job_number')
            selected_job_start = request.POST.get('job_start')
            selected_failure = request.POST.get('failure_selectbox')

            if selected_serial_number and selected_job_number and selected_job_start and selected_failure:
                partition_id = get_partition_id(
                    td_engine, selected_serial_number, selected_job_number, selected_job_start)

                if partition_id:
                    partition_id = int(partition_id)

                    df_clean, dic_tuple_result = execute_troubleshooting_logic(
                        g, td_engine, partition_id, selected_failure)

                    session_results = {
                        'partition_id': partition_id,
                        'messages': "",
                        'df_clean_html': df_clean.to_html(classes='table table-striped table-bordered', index=False) if not df_clean.empty else None,
                        'root_cause_table_html': None,
                        'graph_html': None,
                    }

                    # Root Cause Analysis Table
                    root_cause_table_data = get_root_cause_analysis(
                        df_clean, selected_failure)

                    if root_cause_table_data:
                        session_results['root_cause_table_html'] = pd.DataFrame(root_cause_table_data, columns=[
                                                                                "Root Cause", "Trigger", "Data Channel"]).to_html(classes='table table-striped table-bordered', index=False)
                    else:
                        # This is the "No alerts detected" part
                        session_results['root_cause_table_html'] = session_results[
                            'root_cause_table_html'] = '<span style="color: red; font-weight: bold; font-size: 1.2em;">No alerts detected for this failure.</span>'

                    if not df_clean.empty:
                        net = Network(height="1100px", width="100%",
                                      directed=True, notebook=True)
                        for _, row in df_clean.iterrows():
                            subject = row['Subject']
                            predicate = row['Predicate']
                            object_node = row['Object']
                            status = row['Status']

                            color_subject = "#A7C7E7"
                            color_object = "#A7C7E7"
                            color_predicate = "#A7C7E7"
                            title_subject = f"name:{subject}"
                            title_object = f"name:{object_node}"
                            title_predicate = f"name:{predicate}"

                            if predicate == "hasRootCause":
                                color_subject = "#FFCC99"
                                color_object = "#C5A3FF"
                                title_subject = f"type:failure, name:{subject}"
                                title_object = f"type:Root Cause, name:{object_node}"
                            elif predicate == "isTriggeredBy":
                                color_subject = "#C5A3FF"
                                color_object = "#D2B48C"
                                title_subject = f"type:Root Cause, name:{subject}"
                                title_object = f"type:Trigger, name:{object_node}, value:{status}"
                            elif predicate == "consume":
                                color_subject = "#D2B48C"
                                title_subject = f"type:trigger, name:{subject}"
                                title_object = f"type:data channel, name:{object_node}"
                                if status is False:
                                    color_object = "green"
                                    color_predicate = "green"
                                elif status is True:
                                    color_object = "red"
                                    color_predicate = "red"

                            net.add_node(subject, color=color_subject,
                                         label=subject, title=title_subject)
                            net.add_node(object_node, color=color_object,
                                         label=object_node, title=title_object)
                            net.add_edge(
                                subject, object_node, color=color_predicate, title=title_predicate)

                        net.force_atlas_2based(
                            gravity=-50, central_gravity=0.01, spring_length=200, spring_strength=0.05)

                        # Instead of saving to a file,we get the HTML and store it in the session
                        net_html_string = net.generate_html(notebook=False)
                        session_results['graph_html'] = net_html_string

                    request.session['troubleshooter_results'] = session_results
                    return redirect('troubleshooter_app:troubleshooter_results')
                else:
                    context['messages'].append(
                        "Error: Could not process for the selected criteria.Please make your selections again.")
            else:
                context['messages'].append(
                    "Please select all fields (Serial Number, Job Number, Start Job, and Failure) to proceed.")

    except Exception as e:
        context['messages'].append(f"An unexpected error occurred: {e}")

    return render(request, 'troubleshooter.html', context)


def troubleshooter_results_view(request):
    """
    Renders the troubleshooting results on a separate page.
    This view retrieves the data from the session.
    """
    results = request.session.get('troubleshooter_results')

    if not results:
        return redirect('troubleshooter_app:troubleshooter')

    del request.session['troubleshooter_results']

    context = {
        'partition_id': results.get('partition_id'),
        'messages': results.get('messages'),
        'df_clean_html': results.get('df_clean_html'),
        'root_cause_table_html': results.get('root_cause_table_html'),
        'graph_html': results.get('graph_html'),
    }

    return render(request, 'troubleshooter_results.html', context)

