import pickle as pkl

data_dir = "test1015/data/complex-0.1-0.1-1-0.1-0.05-5agents-12months"

with open(f'{data_dir}/dense_log.pkl', 'rb') as f:
    dense_log = pkl.load(f)

actions = dense_log['actions']

print("First action structure:")
print(actions[0])
print("\nAgent '0' action:")
print(actions[0]['0'])
print(f"Type: {type(actions[0]['0'])}")
