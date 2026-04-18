def save_file_report(result):
    """
    Save the final research report to a local Markdown file
    """
    try:
    # Get the final report content from the last task output
        if hasattr(result, 'task_output') and result.task_output:
            report_content =result.task_output[-1].raw
        else:
            report_content =str(result)
        filename = f"research_report.md"

        #Save to file
        with open(filename,'w',encoding="utf-8") as f:
            f.write(report_content)

        print(f"Report successfully saved to : {filename}" )
    except Exception as e:
        print(f"Error saving report to file: {str(e)}")
