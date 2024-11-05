DEBUG=false

do_detached()
{
    echo "$1$2 has been detached"
}

do_attached()
{
    mntpt="/media/$2"
    [ ! -d "${mntpt}" ] && { echo "mountpoint not exist" ; exit 255 ; }

    # wait for fsck to be finished
    tmout=0
    while ! /bin/mountpoint -q ${mntpt}
      do
        sleep 1
        tmout=$(expr ${tmout} + 1)
        if [ 30 -eq ${tmout} ] ; then
            break
        fi
    done

    if [ -d /etc/automount-hooks.d ]; then
        for i in /etc/automount-hooks.d/*.sh ; do
            if [ -f $i -a -r $i ]; then
                (
                    . $i
                    for fn in $(declare -F | awk '{print $NF}' | grep "hook_")
                    do
                        [ true = ${DEBUG} ] && echo "Starting hook \"${fn}\""
                        eval ${fn} ${mntpt}
                    done
                    unset fn
                )
            fi
        done
        unset i
    fi
}

main()
{
    if [ $# -ne 1 ] ; then
        echo "Please specify directory to be monitored"
        exit 255
    fi

    inotifywait -q -m -e delete,create $1 | while read dir event fn ; do
        case ${event} in
            CREATE*)
                do_attached "${dir}" "${fn}"
                ;;
            DELETE*)
                do_detached "${dir}" "${fn}"
                ;;
        esac
    done
}

main "$@"
