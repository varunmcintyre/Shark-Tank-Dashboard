import plotly.graph_objects as go
import pandas as pd


def _code_mapping(df, src, targ):
    # Get distinct labels
    labels = list(set(list(df[src]) + list(df[targ])))
    # labels = [str(l) for l in labels]
    # Get integer codes
    codes = list(range(len(labels)))

    # Create label to code mapping
    lc_map = dict(zip(labels, codes))

    # Substitute names for codes in dataframe
    df = df.replace({src: lc_map, targ: lc_map})

    return df, labels


def make_sankey(df, lst, vals=None, k=1, **kwargs):
    """ Create a sankey diagram linking src values to
    target values with thickness vals """

    df = sankey_prep(df, lst, k)

    if vals is not None:
        values = df[vals]
    else:
        values = [1] * len(df)

    df, labels = _code_mapping(df, 'src', 'targ')
    link = {'source': df['src'], 'target': df['targ'], 'value': values}
    pad = kwargs.get('pad', 50)

    node = {'label': labels, 'pad': pad}
    sk = go.Sankey(link=link, node=node)
    fig = go.Figure(sk)
    return fig


def sankey_prep(data, lst, k=1):
    """
    aggregates any number of columns by count into a new dataframe,
    and stacks those dataframes to be passed into make_sankey
    """
    # loops through the length of list of columns to be aggregated
    dfs_list = []

    for i in range(len(lst) - 1):
        # aggregate by the source and target with the function count
        this_df = data.groupby([lst[i], lst[i + 1]]).count().reset_index()
        # print("this_df: ", this_df)

        # counts column is the one we are not grouping by
        count_ind = (i + 2) % len(lst)

        # rename columns
        here = this_df.rename(columns={lst[i]: 'src', lst[i + 1]: 'targ', lst[count_ind]: 'count'})
        print("Here", here)

        # add df to list of dfs to be stacked
        dfs_list.append(here)

    # combine the dataframes together
    stacked = pd.concat(dfs_list, axis=0)
    final_stack = stacked[['src', 'targ', 'count']]

    # filters out counts less than a given threshold
    print(final_stack)
    final = final_stack[final_stack['count'] > k]

    return final
