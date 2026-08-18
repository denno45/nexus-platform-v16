from nexus_sdk import NexusSDK
sdk = NexusSDK()
wallet = sdk.create_wallet()
print("Wallet:", wallet['address'][:20])
