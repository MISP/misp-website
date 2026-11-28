---
layout: page
title: Sizing your MISP instance 
permalink: /sizing-your-misp-instance/
toc: true
---

# Sizing your MISP instance

Sizing a MISP instance highly depends on how the instance will be used. The number of users, data ingested, data points used, number of events, number of correlations and API usage are all parameters which should be considered while sizing your instance.

Use the deployment examples below as reference points. Measure response times and resource usage with a representative dataset and concurrent workload before allocating production resources. For MISP 3.0 deployment layouts and a capacity estimate based on those measurements, see [Requirements in the MISP Book](https://www.circl.lu/doc/misp/requirements/#sizing-your-misp-instance).

For diagnosing performance issues and tuning an existing instance, see [MISP performance tuning]({{< relref "misp-performance-tuning.md" >}}).

Some considerations for what might affect your requirements:

- How highly correlating your data is (correlations are generally memory and computation intensive), if you have a high correlation ratio, consider either lowering this with better management of the data (correlate flag on attributes) or by increasing the memory and CPU available;
- Number of samples and attachments directly affect the disk usage;
- Concurrent user counts affect the memory usage and CPU utilisation, especially if you have a list of API users querying MISP frequently;
- Number of remote feeds and servers cached and kept in memory will also increase the memory requirements of the system;
- The amount of logging / activity / longevity of the server can increase the disk requirements both on the database as well as the local log file stash;

Examples from previous MISP deployments:

- 16GB memory and 2 vcpus are quite common for smaller sharing hubs and end-point MISPs;
- large sharing communities (such as the CIRCL private sector community) use 128 GB of memory with 32 physical CPU cores on modern Xeon CPUs;
- The COVID misp community (https://covid-19.iglocska.eu) runs on 8GB of memory with 4 vcpus and serves over a thousand users;
- The training instances we use, run on a meager 2GB of memory and a single vcpu (though we would not recommend using this for anything besides trainings / experimentation);

## Database

Use SSD-backed database storage to reduce I/O latency. For supported database engines and versions, see the [MISP Book software requirements](https://www.circl.lu/doc/misp/requirements/#software-requirements).

The type of storage used by MariaDB can also have an impact of the latency and disk space used. 

## Feed caching

Feed and peer caches use Redis memory according to the sources and values you cache. Measure Redis after refreshing the caches used by your deployment. See [Managing Feeds](https://www.circl.lu/doc/misp/managing-feeds/#feeds).

