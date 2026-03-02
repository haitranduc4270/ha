    import os
    import re
    import string

    #Set working directory
    os.chdir("F:\Data\Reports\sec-edgar-filings")

    # The current directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path=current_dir+'\\R firm'

    # List of words in each group
    group1="Boss, bureauc, cautio, chief, conflict, conservat, control, detail, document, efficien, error, expectat, fail, inform, logic, method, monit, norm, outcom, procedur, regular, solv, standard, uniform"
    group2="Achiev, acqui, aggress, agreem, attack, budget, challeng, charg, client, compet, customer, deliver, direct, driv, excellen, expand, fast, goal, hard, invest, market, mov, outsourc, performanc, position, pressur, profit, rapid, reputation, result, revenue, satisf, scan, signal, speed, strong, success, superior, target, win"
    group3="Capab, certain, cohes, collab, collectiv, commit, consens, cooperat, coordin, cultur, decentr, employ, empower, engag, facilitator, help, hir, human, interper, involv, life, loyal, mentor, mutual, parent, particip, partner, people, relation, retain, reten, skill, social, team, train, workgroup"
    group4="Adapt, begin, chang, creat, discontin, dream, elabor, entrepre, envis, experim, fantas, freedom, futur, idea, init, innovat, intellect, learn, new, origin, pioneer, radic, risk, start, thought, trend, unafra, ventur, vision"

    group1_words=group1.split(", ")
    group2_words=group2.split(", ")
    group3_words=group3.split(", ")
    group4_words=group4.split(", ")

    # Combine all words in each group to a single array
    all_group_words=group1_words+group2_words+group3_words+group4_words

    # Get the list of files' path
    def get_file_paths(data_path):
        file_paths = []
        # r=root, d=directories, f = files
        for r, d, f in os.walk(data_path):
            for file in f:
                if '.txt' in file:
                    file_paths.append(os.path.join(r, file))

        return file_paths


    # Get the word count of each file
    def get_word_count(file_path):
        # Get file name from path
        filename = file_path.split('\\')[-1]
        name = filename.split('.')[0]

        # Extract firm's ticker from file path (Sample_Ticker_10-K_...)
        firm_ticker = name[name.find("R")+2: name.find("_10-K")]

        # Read the file
        with open(file_path, "rb") as text_file:
            text_string = text_file.read().decode("ISO-8859-1")

        # Extract firm's name, year, and report type (full-submission)
        firm_name = text_string[text_string.find("COMPANY CONFORMED NAME:")+25: text_string.find("CENTRAL INDEX KEY:")]
        firm_name = re.sub(r"\s+", " ", firm_name)
        firm_year = text_string[text_string.find("CONFORMED PERIOD OF REPORT:")+27: text_string.find("FILED AS OF DATE:")]
        firm_year = re.sub(r"\s+", " ", firm_year)
        report_type = text_string[text_string.find("CONFORMED SUBMISSION TYPE:")+26: text_string.find("PUBLIC DOCUMENT COUNT:")]
        report_type = re.sub(r"\s+", " ", report_type)


        # Convert all text to lower caser
        text_string = text_string.lower()

        # Split text into lines and get the words of each line
        words_org = []
        words_rmv = []
        for line in text_string.splitlines():
            line = line.strip()
            words_org += line.split(' ')

            # remove text inside [] and <> before splitting
            regex = "(\[(.*?)\]) | (<(.*?)>)"
            line_rmv = re.sub(regex, " ", line)
            words_rmv += line_rmv.split(' ')

        # All words that wont be removed digit and special characters
        all_words_org = []
        for w in words_org:
            # Remove '' in the list
            if (w != ''):
                all_words_org.append(w)

        # All words that will be removed digit and special characters
        all_words_rmv = []
        removed_words = ['--', '_'] + list(string.digits) + ['$', '£', '%', '•', '*', '=', '/']
        word_count = {}

        # Initialize each word_count with value=0
        for word in all_group_words:
            word_count[word] = 0

        # print(len(words_rmv),words_rmv)
        # Process each word
        for w in words_rmv:
            # Remove '' in the list
            if (w != ''):
                contain_rmv = False
                for rm_w in removed_words:
                    # Remove all digit and special characters
                    if rm_w in w:
                        contain_rmv = True
                        break

                # if the word does not contain any digit or special characters
                if (contain_rmv == False):
                    # Count each word in the group
                    for compare_word in all_group_words:
                        if compare_word in w:
                            word_count[compare_word] = word_count[compare_word] + 1
                            break

                    # Add the word to array
                    all_words_rmv.append(w)

        # Initialize each group count with value=0
        group_count = [0, 0, 0, 0]

        # Count the total occurance of each group
        for word in all_group_words:
            # print(word, word_count[word])
            if (word in group1_words):
                group_count[0] += word_count[word]
            elif (word in group2_words):
                group_count[1] += word_count[word]
            elif (word in group3_words):
                group_count[2] += word_count[word]
            else:
                group_count[3] += word_count[word]

        final_value = firm_year + ";" + firm_ticker + ";" + firm_name + ";" + report_type + ";" + str(len(all_words_org)) + ";" + str(
            len(all_words_rmv)) + ";" + str(group_count[0]) + ";" + str(group_count[1]) + ";" + str(
            group_count[2]) + ";" + str(group_count[3]) + "\n"

        return final_value

    # print(get_word_count("20210331_10-K_edgar_data_1837607_0001104659-21-044781.txt"))

    # Store the final result
    final_result=""
    # count words of each file in the data folder
    for file_path in get_file_paths(data_path):
        #print(file_path)
        return_value=get_word_count(file_path)
        print(return_value,end="")
        final_result+=return_value

    # Write the final result to Ouput file
    with open(current_dir+"\Output_R firm.txt", "w",encoding="utf-8") as text_file:
        text_file.write(final_result)