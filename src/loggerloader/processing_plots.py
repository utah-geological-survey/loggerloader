import matplotlib.pyplot as plt
import pandas as pd
import plotly.graph_objects as go
import random
from plotly.offline import iplot
from plotly.subplots import make_subplots
from typing import Optional, Sequence, Union

import plotly.express as px

def scatterplot_by_data_status(old_data, new_data, field_name, title_text="", plot_height=300):
    """
    Generates and displays an interactive Plotly scatter plot comparing two
    time-series datasets for a specified field, color-coded by 'datastatus'.

    The plot shows both 'old_data' and 'new_data' on the same axes,
    distinguishing them by marker shape. It assumes the input DataFrames
    have a datetime index named 'readingdate' when reset and have a field called
    'datastatus'.

    Parameters
    ----------
    old_data : pandas.DataFrame
        DataFrame representing the 'old data' series. Must have a datetime
        index and 'datastatus' column.
    new_data : pandas.DataFrame
        DataFrame representing the 'new data' series. Must have a datetime
        index and 'datastatus' column.
    field_name : str
        The name of the column to plot on the Y-axis (e.g., 'waterelevation').
    title_text : str, optional
        The main title for the plot. The default is an empty string.

    Returns
    -------
    None
        The function displays the Plotly figure but does not return it.
        (See 'Improvements' for a suggestion on returning the figure).
    """
    old_data_temp = old_data.copy()
    new_data_temp = new_data.copy()
    old_data_temp['source'] = 'old data'
    new_data_temp['source'] = 'new data'
    df_combined = pd.concat([old_data_temp, new_data_temp])
    df_combined = df_combined.reset_index().rename(columns={'index': 'readingdate'})

    fig = px.scatter(
        df_combined,
        x='readingdate',
        y=field_name,
        color='datastatus', 
        symbol='source',  
        height = plot_height,
        title=title_text,
        labels={
            'readingdate': 'readingdate',
            'waterelevation': 'Water Elevation',
            'datastatus': 'Data Status'
        }
    )

    fig.update_traces(marker=dict(size=8, line=dict(width=1, color='DarkSlateGrey')))

    fig.update_layout(
        xaxis_title='Datetime Index',
        yaxis_title=field_name.replace('_', ' ').title(), # Dynamically title Y-axis
        legend_title='Data Status and Source',
        hovermode='x unified' # Good for time series data
    )
    return fig

def manual_vs_transducer(manual_data, corrected_wl, siteid):
    '''plot manual measurements for dtwbelowcasing versus corrected_wl data
    data taken directly from loggerloader output
    '''
    fig, ax = plt.subplots(figsize=(10, 6))  # Optional: specify a figure size

    # Plotting water elevation
    ax.plot(manual_data.index, manual_data['dtwbelowcasing'], marker='o', linestyle=None,label='Depth to Water from Manual', color='blue')
    ax.set_xlabel('Reading Date')  # X-axis label
    ax.set_ylabel('Depth to water below casing')  # Y-axis label for the first plot

    # Creating a secondary axis for corrected water pressure
    ax2 = ax.twinx()
    ax2.plot(corrected_wl.index, corrected_wl['corrwl'], color='red', label='Feet of water above transducer')
    ax2.set_ylabel('Feet of water above transducer')  # Y-axis label for the second plot

    plt.title(siteid)
    ax.legend(loc='upper left', bbox_to_anchor=(0.1, 0.9))  # Adjust legend position
    ax2.legend(loc='upper left', bbox_to_anchor=(0.1, 0.95))  # Adjust legend position
    plt.tight_layout()

def manual_vs_transducer_plotly(manual_data, well_data, siteid, corrected=True):
    '''plot manual measurements for dtwbelowcasing versus corrected_wl data
    data taken directly from loggerloader output
    plotly version of the above
    '''
    # Create the figure
    fig = go.Figure()

    if corrected == True:
        field_name ='corrwl'
    else:
        field_name = 'Level'

    # Plotting water elevation (Depth to Water from Manual)
    fig.add_trace(go.Scatter(x=manual_data.index, 
                             y=manual_data['dtwbelowcasing'], 
                             mode='markers', 
                             name='Depth to Water from Manual', 
                             line=dict(color='blue')))
    
    # Plotting corrected water pressure (Feet of water above transducer)
    fig.add_trace(go.Scatter(x=well_data.index, 
                             y=well_data[field_name], 
                             mode='lines', 
                             name='Feet of water above transducer or raw water level reading', 
                             line=dict(color='red'), 
                             yaxis="y2"))
    
    # Create axis labels and title
    fig.update_layout(
        title=siteid,
        xaxis_title='Reading Date',
        yaxis_title='Depth to water below casing',
        yaxis2=dict(
            title='Feet of water above transducer or raw water level reading',
            overlaying='y',
            side='right'
        ),
        legend=dict(x=0.1, y=0.9),
        template="plotly",
        height=600
    )

    # Show the plot
    fig.show()

def stickup_plot(plot_data, locationid):
    '''plot of stickup height over time
    '''
    fig, ax = plt.subplots(figsize=(10, 3)) 
    ax.scatter(plot_data.index, plot_data.current_stickup_height, s=10, color='blue')  # Scatter plot
    ax.plot(plot_data.index, plot_data.current_stickup_height, color='black', lw=0.5, ls='--')  # Scatter plot
    ax.set_xlabel('Reading Date')  # X-axis label
    ax.set_ylabel('Current Stickup Height')  # Y-axis label for the first plot
    plt.title(f"{locationid}")

def processed_vs_manual(siteid, processed_data, manual_data, plot_field='waterelevation'):
    '''Plot of processed transducer data versus manual transducer data, using a common
    field in both datasets. Plot will be titled with the siteid
    THIS MIGHT JUST DO THE SAME THING AS manual_vs_transducer_plotly
    '''
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=processed_data.index, y=processed_data[plot_field], 
                             mode='lines', name='Processed Data', 
                             line=dict(color='red', width=2)))
    fig.add_trace(go.Scatter(x=manual_data.index, y=manual_data[plot_field], 
                             mode='markers', name='Manual Measurement', 
                             marker=dict(color='blue')))
    fig.update_layout(
        title=siteid,
        xaxis_title='Reading Date',
        yaxis_title=f'{plot_field} (ft)',
        legend=dict(x=0, y=1, traceorder='normal', orientation='h', xanchor='left', yanchor='bottom'),
        margin=dict(t=50, b=50, l=50, r=50)
    )
    fig.show()

def plotlystuff(
    datasets: Sequence[pd.DataFrame],
    colnames: Sequence[str],
    chrttypes: Optional[Sequence[str]] = None,
    datatitles: Optional[Sequence[str]] = None,
    chrttitle: str = "",
    colors: Optional[Sequence[str]] = None,
    two_yaxes: bool = False,
    axisdesig: Optional[Sequence[str]] = None,
    axislabels: Optional[Sequence[str]] = None,
    opac: Optional[Sequence[float]] = None,
    plot_height: int = 350,
    reverse_y: Union[bool, Sequence[bool]] = False,
) -> go.Figure:
    """Plots one or more time-series datasets on shared or dual y-axes.

    Args:
        datasets: Sequence of DataFrames indexed by datetime.
        colnames: Column name to plot from each corresponding DataFrame in `datasets`.
        chrttypes: Plotly trace mode per dataset (e.g., ``'lines'``, ``'markers'``,
            ``'lines+markers'``). Defaults to ``'lines'`` for all series.
        datatitles: Legend labels for each trace. Defaults to `colnames`.
        chrttitle: Main chart title displayed at the top of the figure.
        colors: Hex or CSS color strings per trace. Uses a 5-color default palette
            (and random hex colors beyond 5) when None.
        two_yaxes: If True and multiple datasets are passed, plots the first dataset
            on the primary left y-axis (``'y'``) and remaining datasets on the
            secondary right y-axis (``'y2'``).
        axisdesig: Explicit y-axis assignment per trace (``'y'``/``'y1'`` or ``'y2'``).
            Overrides `two_yaxes` when provided.
        axislabels: Two-element sequence ``[primary_label, secondary_label]`` for y-axis
            titles. Defaults to ``['Levels', 'Barometric Pressure']``.
        opac: Opacity values between 0.0 and 1.0 per trace. Defaults to ``0.8`` for all.
        plot_height: Figure height in pixels. Defaults to 350.
        reverse_y: Reverses y-axis orientation (useful for depth-to-water plots). Pass a
            single bool to apply to both axes, or ``[rev_y1, rev_y2]`` to control each
            axis independently.

    Returns:
        go.Figure: The rendered Plotly Figure object.
    """
    num_datasets = len(datasets)

    if axislabels is None:
        axislabels = ["Levels", "Barometric Pressure"]

    # 1. Defaults for series attributes
    if chrttypes is None:
        chrttypes = ["lines"] * num_datasets

    if opac is None:
        opac = [0.8] * num_datasets

    if datatitles is None:
        datatitles = list(colnames)

    # 2. Fix and auto-assign axisdesig
    if axisdesig is None:
        if two_yaxes and num_datasets > 1:
            axisdesig = ["y"] + ["y2"] * (num_datasets - 1)
        else:
            axisdesig = ["y"] * num_datasets
    else:
        axisdesig = ["y" if a == "y1" else a for a in axisdesig]

    # 3. Default color assignment
    if colors is None:
        default_palette = ["#228B22", "#FF1493", "#5acafa", "#663399", "#FF0000"]
        if num_datasets <= len(default_palette):
            colors = default_palette[:num_datasets]
        else:
            colors = [f"#{random.randint(0, 0xFFFFFF):06x}" for _ in range(num_datasets)]

    # 4. Parse axis reversal inputs
    if isinstance(reverse_y, bool):
        rev_y1, rev_y2 = reverse_y, reverse_y
    elif isinstance(reverse_y, (list, tuple)):
        rev_y1 = reverse_y[0] if len(reverse_y) > 0 else False
        rev_y2 = reverse_y[1] if len(reverse_y) > 1 else False
    else:
        rev_y1, rev_y2 = False, False

    # 5. Build plot traces
    data = []
    for i in range(num_datasets):
        trace = go.Scatter(
            x=datasets[i].index,
            y=datasets[i][colnames[i]],
            name=datatitles[i],
            line=dict(color=colors[i]),
            mode=chrttypes[i],
            opacity=opac[i],
            yaxis=axisdesig[i],
        )
        data.append(trace)

    has_secondary = two_yaxes or any(a == "y2" for a in axisdesig)
    right_margin = 140 if has_secondary else 60

    # 6. Primary layout configuration
    layout = go.Layout(
        title=chrttitle,
        xaxis=dict(
            rangeslider=dict(visible=True),
            type="date",
            tickformat="%Y-%m-%d %H:%M",
        ),
        yaxis=dict(
            title=dict(
                text=axislabels[0] if len(axislabels) > 0 else None,
                font=dict(color="#1f77b4"),
                standoff=10,
            ),
            tickfont=dict(color="#1f77b4"),
            autorange="reversed" if rev_y1 else None,
            automargin=True,
        ),
        height=plot_height,
        margin=dict(t=50, b=50, l=60, r=right_margin),
    )

    # 7. Secondary layout configuration
    if has_secondary:
        layout.yaxis2 = dict(
            title=dict(
                text=axislabels[1] if len(axislabels) > 1 else None,
                font=dict(color="#ff7f0e"),
                standoff=10,
            ),
            tickfont=dict(color="#ff7f0e"),
            overlaying="y",
            side="right",
            autorange="reversed" if rev_y2 else None,
            automargin=True,
        )

    fig = go.Figure(data=data, layout=layout)
    fig.show()
    return fig