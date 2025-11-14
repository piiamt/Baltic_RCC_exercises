import requests
import io
import zipfile
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import dates
plt.rcParams.update({'font.size'           : 9, 
                     'mathtext.fontset'    : 'cm',
                     'font.family'         : 'serif',
                     'xtick.direction'     :'in',
                     'ytick.direction'     :'in',
                     'grid.alpha'          : 0.7,
                     'grid.linestyle'      : 'dashed',
                     'axes.linewidth'      : 0.7,
                     'xtick.minor.width'   : 0.7,
                     'ytick.minor.width'   : 0.7,
                     'xtick.major.width'   : 0.7,
                     'ytick.major.width'   : 0.7
                    })
# Colours that work well for colour-blind people:
colors = ['k', '#009e73', '#d55e00', '#cc79a7', '#0072b2', '#e69f00', '#56b4e9']
mm = 1/25.4

url_RCC = 'https://api-baltic.transparency-dashboard.eu/api/v1/export-multiple'
parameters = {
    'id': ['activations_afrr', 'imbalance_volumes_v2'], 
    'start_date': '2025-09-22T00:00',
    'end_date': '2025-09-22T23:59', 
    'output_time_zone': 'EET', 
    'output_format': 'csv'
}

def retrieve_data(url, parameters):
    response = requests.get(url=url_RCC, params=parameters)
    # After running 'response.encoding' determined that response is zipped so:
    file = zipfile.ZipFile(io.BytesIO(response.content))
    data =  pd.read_csv(file.open(file.namelist()[0]), sep=';', engine='python')
    return data

def plot3histograms(data, column, xlabel, xscale, yscale):
    Estonia = data[data['area'] == 'Estonia']
    Latvia = data[data['area'] == 'Latvia']
    Lithuania = data[data['area'] == 'Lithuania']
    fig, ax = plt.subplots(3,1, figsize=(100*mm,140*mm), sharex=True, sharey=True, tight_layout=True)
    if xscale == 'log':
        bins = np.logspace(np.log10(max(1, min(data[column]))), 
                           np.log10(max(data[column])), 30)
    else:
        bins = np.linspace(min(data[column]), 
                           max(data[column]), 30)
    ax[0].hist(Estonia[column], bins=bins, color=colors[4], alpha=0.7, edgecolor='k')
    ax[0].set_ylabel('Estonia')
    ax[0].set_xscale(xscale)
    ax[0].set_yscale(yscale)
    ax[1].hist(Latvia[column], bins=bins, color=colors[2], alpha=0.7, edgecolor='k')
    ax[1].set_ylabel('Latvia') 
    ax[2].hist(Lithuania[column], bins=bins, color=colors[1], alpha=0.7, edgecolor='k')
    ax[2].set_ylabel('Lithuania')
    ax[2].set_xlabel(xlabel)
    plt.savefig('C:/Users/Piia/Documents/CODE/PYTHON/plots/Baltic_RCC'+xlabel+'.pdf', bbox_inches='tight')
    plt.show()

def plottimeseries(data):
    data['time'] = pd.to_datetime(data['datetime_from'], utc=True)
    Estonia = data[data['area'] == 'Estonia']
    Latvia = data[data['area'] == 'Latvia']
    Lithuania = data[data['area'] == 'Lithuania']
    fig, ax = plt.subplots(1,1, figsize=(160*mm,100*mm))
    ESTline, = ax.plot(Estonia['time'], Estonia['id_activations_afrr'], color=colors[4], label='Estonia')
    LVline, = ax.plot(Latvia['time'], Latvia['id_activations_afrr'], color=colors[2], label='Latvia')
    LTline, = ax.plot(Lithuania['time'], Lithuania['id_activations_afrr'], color=colors[1], label='Lithuania')
    # Adding overlay scatter points with their sizes showing imbalance volumes
    minvol = min(data['id_imbalance_volumes_v2'])
    maxvol = max(data['id_imbalance_volumes_v2'])
    ax.scatter(Estonia['time'], Estonia['id_activations_afrr'], 
               s=30*(Estonia['id_imbalance_volumes_v2']-minvol)/(maxvol-minvol), color=colors[4], edgecolor=None)
    ax.scatter(Latvia['time'], Latvia['id_activations_afrr'], 
               s=30*(Latvia['id_imbalance_volumes_v2']-minvol)/(maxvol-minvol), color=colors[2], edgecolor=None)
    ax.scatter(Lithuania['time'], Lithuania['id_activations_afrr'], 
               s=30*(Lithuania['id_imbalance_volumes_v2']-minvol)/(maxvol-minvol), color=colors[1], edgecolor=None)
    ax.set_xlabel('Time (EET)')
    ax.set_ylabel('aFRR activations')
    ax.tick_params(axis='x', rotation=45)
    date_form = dates.DateFormatter("%H:%M")
    ax.xaxis.set_major_formatter(date_form)
    linelegend = ax.legend(handles=[ESTline,LVline,LTline], loc='upper right')
    marker1 = plt.scatter([],[], s=1)
    marker2 = plt.scatter([],[], s=15)
    marker3 = plt.scatter([],[], s=30)
    legend_markers = [marker1, marker2, marker3]
    legend_labels = [str(min(data['id_imbalance_volumes_v2']))+' MW', 
                     str((min(data['id_imbalance_volumes_v2'])+max(data['id_imbalance_volumes_v2']))/2)+' MW', 
                     str(max(data['id_imbalance_volumes_v2']))+' MW']
    dotlegend = ax.legend(handles=legend_markers, labels=legend_labels, title='Imbalance volumes', loc='lower right')
    ax.add_artist(linelegend)
    ax.add_artist(dotlegend)
    plt.savefig('C:/Users/Piia/Documents/CODE/PYTHON/plots/Baltic_RCC_aFRR_timeseries.pdf', bbox_inches='tight')
    plt.show()

response = retrieve_data(url_RCC, parameters)
# The report ID columns are currently merged under the column 'Unnamed: 3' so separating them:
new = response['Unnamed: 3'].str.split(',', n=1, expand=True)
response['id_activations_afrr'] = new[0].astype(float)
response['id_imbalance_volumes_v2'] = new[1].astype(float)
response.drop(columns =['Unnamed: 3'], inplace=True)
response = response.dropna()  # Removing rows with missing values

plot3histograms(response, 'id_activations_afrr', 'aFRR activations', 'linear', 'linear')
plot3histograms(response, 'id_imbalance_volumes_v2', 'Imbalance volumes (MW)', 'linear', 'linear')
plottimeseries(response)