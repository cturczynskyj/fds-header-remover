import os
import shutil
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DEFAULT_ROM_FOLDER = 'fds_roms'
DEFAULT_HEADERLESS_FOLDER = 'headerless_roms'

def main():
    for root, dirs, files in os.walk(DEFAULT_ROM_FOLDER):
        for file_name in files:

            # don't process any non-fds files
            if not file_name.endswith(".fds"):
                continue

            # path for unmodified files
            file_path = os.path.join(root, file_name)

            truncated_data = None
            if os.path.getsize(file_path) > 16: # if file size is larger than 16 bytes
                with open(file_path, mode='rb') as file:
                    # read first 16 bytes (the header)
                    data = file.read(16)
                    try:
                        string_content = data.decode('utf-8')
                        if string_content.startswith('FDS'):
                            # if the first 16 bytes starts with FDS then there is a header
                            # so let's populate the truncated_data with the rest of the file
                            truncated_data = file.read()
                    except UnicodeDecodeError:
                        logger.warning(f"Unable to decode header for '{file_path}'")

            # get path to write to
            path = root.split(os.sep)
            headerless_path = os.path.join(DEFAULT_HEADERLESS_FOLDER, file_name)
            if len(path) != 0:
                headerless_path = os.path.join(DEFAULT_HEADERLESS_FOLDER, os.sep.join(path[1:]), file_name)

            # create directories for file
            directory_to_write_to = os.path.dirname(headerless_path)
            if not os.path.exists(directory_to_write_to):
                try:
                    os.makedirs(directory_to_write_to)
                except OSError as exc:
                    if exc.errno != errno.EEXIST:
                        raise

            if truncated_data is not None:
                logger.info(f"Writing with removed header: {headerless_path}")

                # write the file with first 16 bytes removed
                with open(headerless_path, mode='wb') as writer:
                    writer.write(truncated_data)
            else:
                logger.info(f"No header found, copying: {headerless_path}")

                # just copy the file to the headerless folder
                shutil.copyfile(file_path, headerless_path)

if __name__ == "__main__":
    main()
