from kaggle.api.kaggle_api_extended import KaggleApi

api = KaggleApi()
api.authenticate()

datasets = api.dataset_list(search="crypto", page=1, max_size=3)  # use max_size instead of page_size
print("Datasets found:", [d.ref for d in datasets])
